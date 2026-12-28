# PR0 Static Test-Discovery Manifest Schema, Import-Identity Receipt and Dynamic-Template Evidence Contract — Batch 340

**Document ID:** MINDLOOM-ARCH-345  
**Research batch:** 340  
**Status:** IN_RESEARCH / DRAFT — static test inventory contract; no parser or tests created  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 337–344

---

## 1. Executive result

This batch defines the canonical static test-discovery evidence model. It separates:
- test file path inventory;
- importable module identity under a specific invocation;
- statically declared test methods;
- dynamic test-registration templates;
- subTest families;
- benchmark scripts and support helpers;
- runtime CI outcomes.

A single source file can be loaded under different module names in different CI commands. The manifest must retain one source-path identity and multiple invocation-specific module-identity records. It must not merge these contexts or claim they were loaded simultaneously.

The model is report-only. It does not import tests, call unittest discovery, instantiate TestCase classes, run subTest loops, or execute dynamic registration.

## 2. Pinned discovery contexts

### 2.1 Main unit-test discovery

| Field | Value |
|---|---|
| Workflow | .github/workflows/mindloom-tests.yml |
| Command | python -m unittest discover -s tests -v |
| Python | 3.12 |
| Start directory | tests |
| Pattern | test*.py (unittest default) |
| Top-level directory | tests (default when not supplied) |
| Module identity | path relative to tests, e.g. test_engine_dependency_audit |
| Runtime import | unittest imports discovered modules |
| Static parser behavior | never run discovery/import modules |

### 2.2 Dependency-audit explicit module run

| Field | Value |
|---|---|
| Workflow | .github/workflows/engine-dependency-audit.yml |
| Command | python -m unittest tests.test_engine_dependency_audit -v |
| Python | 3.13 |
| Module identity | tests.test_engine_dependency_audit |
| Top-level context | repository root |
| Static parser behavior | record explicit module identity only |

### 2.3 Optional adapter smoke

| Group | Explicit module names | Python |
|---|---|---|
| science-core | tests.test_engine_input_contracts; tests.test_symbolic_math_executor; tests.test_statistics_probability; tests.test_subject_engine_capability_matrix | 3.13 |
| chemistry | tests.test_chemistry_optional_adapters | 3.13 |
| language-nlp | tests.test_engine_edge_cases | 3.13 |

These are separate explicit-module invocations and do not prove complete test discovery.

### 2.4 Manual benchmark

| Field | Workflow command | Identity |
|---|---|---|
| Benchmark script | python tests/subject_topic_benchmark.py | __main__ |
| Helper import | from benchmark_checkpoint import ... | benchmark_checkpoint under tests script path |
| Module-docstring alternative | python -m tests.subject_topic_benchmark | tests.subject_topic_benchmark |
| Helper resolution under -m | root benchmark_checkpoint.py absent; tests directory is not necessarily a top-level root | SEARCH_PATH_DEPENDENT / likely unresolved |

The benchmark is not a unittest module because it does not match test*.py.

## 3. Canonical record schema

### 3.1 TestPathRecord

Required fields:
- test_path_id;
- repository;
- source_commit;
- root_tree_sha;
- normalized_path;
- blob_sha;
- raw_sha256;
- file_size_bytes;
- source_encoding;
- source_role;
- discovery_pattern_match;
- package_ancestry;
- path_inventory_status.

Source roles:
- UNIT_TEST_MODULE;
- REGRESSION_TEMPLATE_MODULE;
- METAMORPHIC_TEST_MODULE;
- BENCHMARK_SCRIPT;
- BENCHMARK_SUPPORT;
- TEST_AUDIT_TOOL;
- TEST_PACKAGE_MARKER;
- OTHER_TEST_SUPPORT.

### 3.2 TestModuleIdentityRecord

Required fields:
- module_identity_id;
- test_path_id;
- invocation_context_id;
- import_module_name;
- top_level_dir;
- start_dir;
- discovery_pattern;
- package_kind;
- relative_module_path;
- sys_path_assumptions;
- import_identity_status.

Identity key:
(repository commit, source path, module name, invocation context).

Do not use only path or only module name as a unique key.

### 3.3 TestMethodRecord

Required fields:
- method_record_id;
- test_path_id;
- module_identity_id;
- class_qualname;
- method_name;
- source span;
- method_kind (STATIC_TEST_METHOD, HELPER_METHOD, FIXTURE_METHOD, OTHER);
- test_prefix_match;
- static_definition_status.

Only a method defined in source is a STATIC_TEST_METHOD. Runtime-generated methods are represented by TestTemplateRecord.

### 3.4 TestTemplateRecord

Required fields:
- template_id;
- test_path_id;
- source loop span;
- registration helper span;
- literal range bound;
- registration call count;
- subject/capability literal arguments;
- dynamic name expression span;
- represented expansion count;
- capture/closure proof;
- runtime_materialized = false.

For EX14:
- eight templates;
- each range bound is 25;
- one _register call per loop;
- represented total 200;
- no 200 individual method records.

### 3.5 SubTestFamilyRecord

Required fields:
- subtest_family_id;
- test_path_id;
- parent test method;
- subTest call span;
- controlling loop/iterable source span;
- literal iteration count only if directly bounded;
- subtest parameter names;
- runtime count status.

A subTest family is not a separate TestMethodRecord. Do not multiply method count by the number of subTest contexts.

### 3.6 RuntimeOutcomeRecord

Runtime outcomes are sourced only from CI artifacts/logs:
- CI run ID;
- job ID;
- workflow commit;
- command identity;
- test module/method identity if available;
- status (PASS, FAIL, SKIP, ERROR, NOT_RUN, NO_ARTIFACT);
- result count;
- artifact/log digest.

Source presence is not a runtime PASS. A historical 655-test CI total is not a substitute for a current test-path manifest.

## 4. Discovery and import identity rules

- The main unit workflow uses start_dir=tests and does not specify top_level_dir; record top_level_dir=tests.
- Explicit module commands use tests.* names and repository-root context.
- The same path under two invocation contexts gets two TestModuleIdentityRecords.
- Different module identities are not merged even if the source path and blob SHA are identical.
- Test files must be valid importable module names under the invocation's top-level directory.
- A source path not matching test*.py can still be a benchmark/helper/test-support file, but is not a default unittest discovery module.
- Nested directories require exact __init__.py/package evidence under Python 3.12.
- If load_tests exists, record its source and possible discovery override; never call it.
- If import errors/skips are present in CI logs, preserve them as RuntimeOutcomeRecord rather than changing the static path record.
- Do not infer that a file was collected solely because it matches test*.py; runtime import can fail.

## 5. Dynamic test registration and subTest semantics

### 5.1 EX14 regression templates

- Eight static loops in tests/test_engine_regression_200.py.
- Each loop has literal range(25) and one _register call.
- _register uses setattr to attach a generated method to EngineRegression200Tests.
- Runtime import of the module materializes 200 methods.
- Static report emits eight template records and represented count 200.
- No generated method names are evaluated or fabricated.

### 5.2 EX16 metamorphic methods

- Eight ordinary test methods.
- subTest calls create runtime subtest contexts.
- Each method remains one TestMethodRecord.
- The test names and invariant family are source metadata, not an independent oracle certification.

### 5.3 Other subTest loops

Known examples include:
- subject/capability loops in test_subject_engine_capability_matrix;
- subject loops in test_subject_engine_batch;
- distribution/alternative loops in test_statistics_probability;
- input-value loops in test_engine_edge_cases and test_engine_input_contracts;
- test-binding loops in test_engine_dependency_audit.

The parser records subTest source spans and parent methods. It does not execute loops or invent subtest records.

## 6. load_tests and collection customization

For each package/module:
- detect a top-level function named load_tests;
- detect package-level load_tests in __init__.py;
- record direct calls to TestLoader/TestSuite/loadTestsFrom*;
- classify computed/custom loading as unresolved;
- do not invoke the hook or test loader.

Batch 339 found no load_tests/TestLoader/TestSuite references in the 36 known test modules or tests/__init__.py. This status applies only to those paths.

## 7. Source role separation

| Path | Role | Discovery |
|---|---|---|
| tests/test_engine_regression_200.py | REGRESSION_TEMPLATE_MODULE | test*.py |
| tests/test_engine_metamorphic_properties.py | METAMORPHIC_TEST_MODULE | test*.py |
| tests/subject_topic_benchmark.py | BENCHMARK_SCRIPT | not test*.py |
| tests/benchmark_checkpoint.py | BENCHMARK_SUPPORT | not test*.py |
| scripts/audit_engine_dependencies.py | TEST_AUDIT_TOOL | not test*.py |
| tests/__init__.py | TEST_PACKAGE_MARKER | package context only |

The benchmark script and audit tool can import application modules and access runtime/provider state. They must not be executed by the static parser.

## 8. Deterministic IDs and report digest

- TestPathRecord ID: source commit + normalized path + blob SHA.
- TestModuleIdentityRecord ID: TestPathRecord ID + module name + invocation context ID.
- TestMethodRecord ID: path ID + class qualname + method name + source span.
- TestTemplateRecord ID: path ID + extractor pattern ID + loop source span.
- SubTestFamilyRecord ID: parent method ID + subTest source span.
- RuntimeOutcomeRecord ID: workflow run/job + invocation context + outcome identity.

All IDs are deterministic from immutable source/context fields. Runtime outcomes are separate mutable evidence snapshots and must not alter source record identity.

## 9. Completeness and error states

- PATH_COMPLETE — exact path and blob known.
- MODULE_IDENTITY_RESOLVED — module name and invocation context proven.
- MODULE_IDENTITY_AMBIGUOUS — more than one import spelling/path candidate.
- SOURCE_PARSE_FAILED — encoding or syntax prevents AST inventory.
- DYNAMIC_TEMPLATE — source loop/registration creates methods at runtime.
- SUBTEST_FAMILY — subTest context under one test method.
- RUNTIME_OUTCOME_UNKNOWN — no matching CI artifact.
- DISCOVERY_SCOPE_PARTIAL — full tree or nested package inventory missing.
- COLLECTION_CUSTOMIZED — load_tests or custom loader found.
- COLLECTION_NOT_EVALUATED — static parser deliberately did not run unittest discovery.

No path or method is silently dropped when a module import fails.

## 10. Required validation fixtures

- T01: same file under top-level test_name and package-qualified tests.test_name identities.
- T02: default test*.py pattern includes test_name.py and testname.py.
- T03: benchmark_name.py does not match test*.py.
- T04: nested test package with __init__.py is discovered.
- T05: nested directory without __init__.py is not assumed discoverable under Python 3.12.
- T06: package load_tests is surfaced but never called.
- T07: EX14 loop produces one template record, not 25 source methods.
- T08: eight EX14 templates represent 200 methods.
- T09: EX16 subTest loops remain eight test methods.
- T10: string payload containing __import__ does not create a dynamic import edge.
- T11: test import syntax failure is SOURCE_PARSE_FAILED, not omitted.
- T12: explicit module command has its own module identity context.
- T13: benchmark direct-script helper import is distinct from -m package invocation.
- T14: no CI run means runtime outcome UNKNOWN.

Fixtures are specifications only; no files or tests are created.

## 11. Current status and authorization

- Static test-discovery manifest schema is defined.
- Invocation-specific module identity receipts are specified.
- Dynamic templates and subTest families are separate record types.
- 36 known test modules and two benchmark support/script paths are classified; the complete tree remains unavailable.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 12. Next batch

**Batch 341 — PR0 CI Test-Path Reconciliation, Historical Run Evidence and Static Manifest Completeness Decision.**

- Compare all 36 known test modules and workflow references against the historical CI run evidence.
- Identify remaining test modules named by CI/architecture history but not yet in the 112-path closure.
- Separate historical test counts, current source paths, skipped tests and benchmark-only scripts.
- Define the evidence threshold for a PARTIAL versus COMPLETE test manifest.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
