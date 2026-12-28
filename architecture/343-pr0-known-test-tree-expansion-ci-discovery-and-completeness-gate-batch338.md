# PR0 Known-Path Test-Tree Expansion, Remaining CI Test Modules and Source-Manifest Completeness Gate — Batch 338

**Document ID:** MINDLOOM-ARCH-343  
**Research batch:** 338  
**Status:** PARTIAL — CI-referenced test paths expanded; full test tree still unavailable  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 258, 321–323, 337 and 342

---

## 1. Executive result

This batch reconciles the actual CI test discovery commands with the source-path inventory.

Newly fetched paths:
- tests/test_symbolic_math_executor.py;
- tests/subject_topic_benchmark.py;
- tests/benchmark_checkpoint.py.

All three were fetched from the pinned commit and their Git blob SHAs are recorded below. The test file adds one known unittest module; the benchmark script and checkpoint helper are separate non-discovery source roles.

The known-path closure expands from 109 to **112 paths: 92 Python files and 20 non-Python files**. The known test_*.py module count is now **36**, but the full test tree is not enumerated and no claim of test-manifest completeness is made.

The main CI workflow runs python -m unittest discover -s tests -v. In Python 3.12, unittest discovery defaults to the pattern test*.py, recursively discovers importable test modules, and imports those modules. The runtime audit script's test-binding scan instead uses glob("test_*.py") in the immediate tests directory. That is a narrower source scan and cannot be used as a complete representation of CI test discovery.

## 2. New exact source paths

| Path | Blob SHA | Lines | Role |
|---|---|---:|---|
| tests/test_symbolic_math_executor.py | 628b265494431a25134a0db63fd657046714c46d | 41 | unittest module for symbolic math |
| tests/subject_topic_benchmark.py | cbd71e4fd7eee5772a09526ad1afa6245e0dc4dc | 665 | manually dispatched live topic benchmark |
| tests/benchmark_checkpoint.py | 77c0bc4d2916dce3987e6677139add339dfd259a | 76 | benchmark checkpoint helper |

A repository-root benchmark_checkpoint.py was not found at the exact pinned path. The observed helper target is tests/benchmark_checkpoint.py.

## 3. CI test discovery semantics

### 3.1 Main test workflow

The pinned .github/workflows/mindloom-tests.yml:
- sets Python 3.12;
- installs requirements.txt, requirements-optional/science-core.txt, pypdf and httpx;
- imports api.index to assert required API routes;
- runs python -m unittest discover -s tests -v.

No -p pattern is supplied. Python 3.12 unittest defaults to test*.py, not specifically test_*.py. Discovery recursively searches the start directory for importable test modules. Test discovery imports each discovered module; it is not a static file scan.

### 3.2 Package recursion

tests/__init__.py exists, so tests is a regular package. Under Python 3.12, subdirectories containing tests must also be regular packages with __init__.py for recursive discovery. Namespace-package discovery support was removed in Python 3.11 after earlier support was unreliable.

Because the complete Git tree is unavailable:
- nested test directories are not known;
- their __init__.py status is not known;
- possible load_tests hooks are not exhaustively inventoried;
- the exact test file count discovered by CI cannot be reconstructed from the current path set.

### 3.3 Engine dependency audit workflow

The pinned .github/workflows/engine-dependency-audit.yml:
- uses Python 3.13;
- runs scripts/audit_engine_dependencies.py;
- runs python -m unittest tests.test_engine_dependency_audit -v;
- runs explicit optional adapter test modules by group.

This workflow's module import name tests.test_engine_dependency_audit differs from the likely top-level test_engine_dependency_audit module name used by unittest discover -s tests, because that command defaults top_level_dir to its start directory. These are separate CI processes/jobs; preserve the invocation context and do not merge their module identities.

### 3.4 Audit script's narrower test scan

scripts/audit_engine_dependencies.py scans:
- (ROOT / "tests").glob("test_*.py");
- immediate children only;
- exact test_*.py prefix pattern.

This differs from unittest discovery:
- test*.py matches a broader filename pattern;
- unittest discovery recursively traverses eligible package directories;
- the audit script does not recurse into nested test packages;
- the audit script imports runtime modules and constructs GlobalCore, so it is not a safe static parser.

The audit script's test-binding index is useful as one source of test evidence, but it cannot prove complete CI test coverage or serve as EX15/EX18's complete test manifest.

## 4. Test module inventory and count

The known test_*.py files currently comprise:
- 9 historical core test modules;
- 8 supplementary test modules from Batch 316;
- 18 additional CI-audit modules from Batches 331 and 337;
- 1 symbolic math test module from this batch.

Total known test_*.py modules: **36**.

This is not the repository's full test file count. The main workflow's discovery command may find additional nested or previously unenumerated files.

The following are not test_*.py discovery modules:
- tests/subject_topic_benchmark.py;
- tests/benchmark_checkpoint.py.

They are still source-scope paths and should be included in the broader evaluation/tooling manifest.

## 5. Benchmark script and helper

### 5.1 Import and execution context

tests/subject_topic_benchmark.py:
- inserts repository root into sys.path;
- imports src.ai_engine.AIEngine;
- imports src.engines.global_core.GlobalCore;
- imports benchmark_checkpoint helpers from the same tests directory;
- imports src.ai_provider_policy.model_token_budgets;
- contains the 25-subject benchmark prompt matrix;
- is executed by the workflow only when workflow_dispatch is selected;
- requires GROQ_API_KEY and writes report/checkpoint artifacts.

It is not part of unittest discovery because its filename does not match test*.py. It is a manually dispatched live provider benchmark, not an ordinary unit test.

### 5.2 Helper target

The benchmark imports from benchmark_checkpoint after inserting repository root at sys.path[0]. When executed as python tests/subject_topic_benchmark.py, the script directory tests is also the initial sys.path[0] and remains available after the root insertion; the helper can resolve to tests/benchmark_checkpoint.py.

The module docstring also advertises python -m tests.subject_topic_benchmark. Under that invocation, repository root is the top-level search path and the unqualified benchmark_checkpoint import may not resolve to tests/benchmark_checkpoint.py. The exact root-level benchmark_checkpoint.py path is absent. This is a static invocation-mode mismatch candidate; no execution was performed.

### 5.3 Scope restrictions

The static parser must:
- record the benchmark as a benchmark/evaluation script, not a unittest module;
- record the helper as a support module;
- never execute the benchmark or import AIEngine/GlobalCore;
- never access GROQ_API_KEY or other secrets;
- never write checkpoint/report artifacts;
- preserve benchmark topic prompts as test inputs, not engine declarations.

## 6. Source-role classifications

| Role | Examples | Included in source manifest | Counted as unittest module |
|---|---|---:|---:|
| UNIT_TEST_MODULE | tests/test_*.py | yes | yes, if importable/discovered |
| REGRESSION_TEMPLATE_MODULE | test_engine_regression_200.py | yes | yes; 8 templates represent 200 generated methods |
| METAMORPHIC_TEST_MODULE | test_engine_metamorphic_properties.py | yes | yes; 8 methods |
| BENCHMARK_SCRIPT | subject_topic_benchmark.py | yes | no |
| BENCHMARK_SUPPORT | benchmark_checkpoint.py | yes | no |
| TEST_AUDIT_TOOL | scripts/audit_engine_dependencies.py | yes | no |
| TEST_PACKAGE_MARKER | tests/__init__.py | yes | no |

A path may have multiple evidence roles, but it must have one canonical path identity.

## 7. Test discovery completeness gate

The test manifest may be marked COMPLETE only when:
1. The pinned recursive Git tree is fully acquired and not truncated.
2. Every path under tests/ is recorded with mode/type/blob SHA.
3. Every file matching the pinned Python 3.12 unittest discovery pattern test*.py is identified.
4. Every nested directory's __init__.py status is known.
5. Any package load_tests function is identified and its static behavior classified.
6. Every discovered test module has a stable importable module identity under the exact invocation's top_level_dir.
7. Test import failures/syntax errors/skips are represented as separate evidence states.
8. Dynamically generated test templates are reported as templates, not fabricated source methods.
9. Non-discovery benchmark/support scripts are included in a separate evaluation/tooling role.
10. The complete path set is reconciled with the workflow's actual discovery command and explicit test module commands.

Do not run unittest discovery as the inventory mechanism: discovery imports test modules and executes their module-level code. Use a static Git tree and AST source inspection.

## 8. New findings

- TEST001 — CI uses default unittest pattern test*.py, while the runtime audit script scans only immediate test_*.py files.
- TEST002 — test discovery imports modules; it is not a safe static inventory method.
- TEST003 — nested test directories and __init__.py status remain unknown without full tree.
- TEST004 — tests/test_engine_dependency_audit.py is imported under different module-name contexts across CI commands.
- TEST005 — subject_topic_benchmark.py is a manual live-provider benchmark, not a unittest module.
- TEST006 — benchmark helper is imported unqualified from the tests directory.
- TEST007 — benchmark docstring's python -m invocation may not resolve the unqualified helper import.
- TEST008 — 36 known test_*.py modules do not prove full test-tree completeness.
- TEST009 — generated regression methods must remain eight source templates / 200 represented methods.

## 9. Current known-path closure

| Category | Paths |
|---|---:|
| Batch 337 known closure | 109 |
| tests/test_symbolic_math_executor.py | 1 |
| tests/subject_topic_benchmark.py | 1 |
| tests/benchmark_checkpoint.py | 1 |
| **Current known closure** | **112** |
| Python files | 92 |
| Non-Python files | 20 |
| Known test_*.py modules | 36 |

Full Git tree and complete test inventory remain PARTIAL.

## 10. Current status and authorization

- Three CI-referenced source paths fetched and SHA-bound.
- 36 known test_*.py modules now documented; this is not the full repository test set.
- CI default test discovery semantics and narrower audit-script glob are reconciled.
- Benchmark and checkpoint support scripts are separated from unittest modules.
- Potential benchmark docstring/module invocation mismatch recorded without executing the script.
- Known closure is 112 paths / 92 Python / 20 non-Python.
- Full tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 11. Next batch

**Batch 339 — PR0 Test Module Import Identity, Discovery Collision and Dynamic Test-Registration Audit.**

- Map the exact module names produced by the main unittest discover command versus explicit module invocation.
- Audit dynamic test registration in the 200-case regression file and any load_tests hooks.
- Detect import-name collisions, duplicate discovery and skipped/unimportable test modules.
- Define static test discovery without importing modules or running provider-backed benchmarks.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
