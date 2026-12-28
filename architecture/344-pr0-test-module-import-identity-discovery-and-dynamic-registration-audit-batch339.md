# PR0 Test Module Import Identity, Discovery Collision and Dynamic Test-Registration Audit — Batch 339

**Document ID:** MINDLOOM-ARCH-344  
**Research batch:** 339  
**Status:** PARTIAL — 36 known test modules screened; full test tree unavailable  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 258, 337–343

---

## 1. Executive result

This batch screens the 36 known test_*.py modules for:
- import identity under different CI invocation forms;
- dynamic test registration;
- load_tests/TestLoader/TestSuite customization;
- subTest loops versus dynamically generated test methods;
- string payloads that resemble executable imports;
- source-root and helper import ambiguity.

Findings:
- The only confirmed dynamic unittest method registration in the 36 known test modules is tests/test_engine_regression_200.py: eight top-level range(25) templates call _register, which uses setattr to install 200 methods.
- tests/test_engine_metamorphic_properties.py defines eight ordinary methods and uses subTest loops; those subtests are not additional test methods.
- No load_tests, TestLoader, TestSuite or skipIf/skipUnless/skipTest hook was found in the 36 known test modules in this source-text scan. This is not proof about unenumerated files.
- Several tests contain source-like strings with __import__ text as malicious input payloads; these are string constants, not executable Call nodes.
- CI invokes the same test path under different module names in separate jobs: unittest discovery with start directory tests versus explicit tests.test_* module names.
- No automated test loader or test module was executed.

## 2. Test module import identity by CI invocation

### 2.1 Main unit test job

The main workflow invokes:
python -m unittest discover -s tests -v

No top_level_dir or pattern is passed. Python 3.12 defaults:
- pattern = test*.py;
- top_level_dir = start directory when not supplied;
- test discovery imports each discovered test module.

For a root-level file tests/test_example.py, the module identity under this invocation is derived relative to tests as test_example, not necessarily tests.test_example. Nested package paths produce module names relative to the selected top-level directory.

### 2.2 Explicit test module job

The dependency audit workflow invokes:
python -m unittest tests.test_engine_dependency_audit -v

This uses the explicit module identity tests.test_engine_dependency_audit, with repository root as the package import context.

### 2.3 Optional adapter smoke jobs

The optional matrix invokes explicit names such as:
- tests.test_engine_input_contracts;
- tests.test_symbolic_math_executor;
- tests.test_statistics_probability;
- tests.test_subject_engine_capability_matrix;
- tests.test_chemistry_optional_adapters;
- tests.test_engine_edge_cases.

These use the tests.* package-qualified module names.

### 2.4 Consequence

The same source path may be loaded under a different module name in separate CI processes:
- test_engine_dependency_audit under discovery;
- tests.test_engine_dependency_audit under explicit module invocation.

These are separate jobs/processes in the current workflows, so they do not imply simultaneous duplicate module objects. However, the static report must preserve invocation-specific module identities and must not merge them solely by path.

## 3. Dynamic test registration audit

### 3.1 Confirmed dynamic registration

Only tests/test_engine_regression_200.py has the confirmed pattern:
- _register at lines 38–46;
- setattr installs a generated method on EngineRegression200Tests;
- eight top-level for i in range(25) loops at lines 50–237;
- exactly one _register call per loop;
- eight static templates represent 200 dynamically installed unittest methods.

The parser must emit:
- eight template records;
- eight literal expansion counts of 25;
- represented total 200;
- no fabricated AST FunctionDef records for the generated methods;
- no loop execution, closure construction, f-string evaluation or setattr call.

### 3.2 Metamorphic methods

tests/test_engine_metamorphic_properties.py defines eight ordinary test methods. These methods use subTest loops for:
- scale factors;
- foreground/background swaps;
- premise permutations/duplication;
- translation/positive scaling;
- permutation of values.

A subTest is a runtime subtest context inside one test method. It is not a new test method definition and must not be counted as a generated method.

### 3.3 Other loops and synthetic objects

The remaining known test modules contain loops, comprehensions, subTest calls and local synthetic objects for test isolation. The scan did not find another setattr-based test method registrar or a load_tests hook.

Examples:
- test_subject_engine_capability_matrix uses subTest for subject/capability rows;
- test_subject_engine_batch uses subTest for subject-level assertions;
- test_statistics_probability uses subTest for distribution and alternative cases;
- test_ai_engine_model_policy uses type(...) to create local response/chat test doubles;
- test_response_contract and test_teaching_sequence_contract use comprehensions to build boundary inputs.

These constructs do not register additional unittest methods.

## 4. No load_tests hook found in known modules

The 36 known test_*.py files and tests/__init__.py were screened for:
- def load_tests;
- loadTestsFrom*;
- TestLoader;
- TestSuite;
- custom test discovery hooks.

No match was found in the inspected paths.

The absence claim is scoped to the 36 known test modules and tests/__init__.py only. A full Git tree is still required to rule out nested test packages or additional test files with load_tests customization.

## 5. String payloads versus executable calls

Known test cases contain source-like strings used as adversarial inputs:
- test_cross_discipline_capabilities.py contains "__import__('os').system('whoami')" in a string payload;
- test_safe_math_executor.py passes "__import__('os').system('id')" as an expression string;
- test_symbolic_math_executor.py passes "__import__('os') = 1" as an expression string.

These are test data. In the test module AST they are Constant string nodes, not Call(func=Name("__import__")) nodes.

The import/security parser must:
- inspect AST node types, not raw substring matches;
- record the string as a payload fixture only if the relevant test grammar recognizes it;
- not emit a dynamic import edge for the test module;
- not execute the payload;
- not treat its text as an instruction to the parser.

## 6. Test discovery and static inventory boundary

Python unittest discovery imports test modules after identifying them. Module-level code can therefore:
- register dynamic methods;
- create module globals;
- instantiate objects;
- execute arbitrary test-module initialization code.

The static PR0 inventory must not use unittest discovery to enumerate tests. It must:
1. obtain all paths from the complete pinned Git tree;
2. apply the exact test*.py pattern statically;
3. apply package recursion rules using __init__.py path records;
4. inspect load_tests hooks without calling them;
5. derive module names from the exact invocation's top_level_dir;
6. identify dynamic test templates without evaluating them;
7. preserve import errors/unknown states only when separately observed by CI artifacts, not by importing tests during inventory.

## 7. Benchmark invocation context

tests/subject_topic_benchmark.py:
- direct workflow command is python tests/subject_topic_benchmark.py;
- this direct script context places the tests directory on sys.path, allowing the unqualified benchmark_checkpoint helper import;
- the module docstring also advertises python -m tests.subject_topic_benchmark;
- under -m invocation the tests directory is not automatically a top-level import root, while root benchmark_checkpoint.py is absent at the pinned path.

This is a potential invocation-mode mismatch, not a confirmed runtime failure. No benchmark command was run.

## 8. Findings

- TEST010 — same test path is invoked under different module names across discovery and explicit CI jobs.
- TEST011 — EX14's eight regression templates dynamically install 200 test methods.
- TEST012 — subTest loops are not dynamic test method registration.
- TEST013 — no load_tests/TestLoader/TestSuite hook found in 36 known modules; full-tree status remains unknown.
- TEST014 — test doubles created with type(...) are not test method registration.
- TEST015 — source-like __import__ strings are data, not executable imports.
- TEST016 — benchmark docstring's -m invocation may not resolve its unqualified helper import.
- TEST017 — test discovery imports modules and cannot be used by the static parser.
- TEST018 — audit script's test_*.py glob is narrower than CI's test*.py recursive discovery.

## 9. Current known-path closure

The current closure remains:
- 112 paths;
- 92 Python files;
- 20 non-Python files;
- 36 known test_*.py modules;
- 1 benchmark script and 1 benchmark helper, neither matching test*.py.

The complete repository test tree is not known. No test count from the historical 655-test CI run is used as a substitute for the path manifest.

## 10. Current status and authorization

- 36 known test modules screened for dynamic registration and discovery hooks.
- EX14 remains the only confirmed dynamic test method generator in the known test set.
- EX16 subTest loops are separated from method generation.
- CI import identities are preserved by invocation context.
- String payloads are separated from executable AST calls.
- No test discovery, test import, test execution or benchmark execution was performed.
- Full Git tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 11. Next batch

**Batch 340 — PR0 Static Test-Discovery Manifest Schema, Import-Identity Receipt and Dynamic-Template Evidence Contract.**

- Define canonical test path, test module, test method, subTest family and dynamic-template records.
- Specify discovery pattern/top-level directory semantics per CI command.
- Define module identity receipts for discovery versus explicit module invocation.
- Define safe reporting for import failures, skipped tests and load_tests hooks without importing modules.
- Reconcile historical CI counts separately from static source inventory.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
