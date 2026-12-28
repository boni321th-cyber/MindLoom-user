# PR0 Test Inventory Drift, Duplicate Execution and Cross-Runner Identity Threat Model — Batch 350

**Document ID:** MINDLOOM-ARCH-355  
**Research batch:** 350  
**Status:** IN_RESEARCH / DRAFT — identity and drift threat model; no test execution or source changes  
**Pinned baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 345–354

---

## 1. Executive result

The test manifest must protect against three different failure classes:

1. **Inventory drift:** source test intent changes without the expected CI manifest changing.
2. **Duplicate module identity:** one physical source path is imported under two module names, creating separate module objects and potentially duplicated state.
3. **Cross-runner duplication or omission:** the same source tests run under multiple workflow jobs/runtimes, or one runner collects tests another runner ignores.

A test file path is not a complete identity. The canonical model requires source identity, module identity, runner invocation identity and execution identity.

One concrete alias risk is confirmed from source spellings:
- `tests/test_subject_topic_benchmark.py` imports `subject_topic_benchmark` as a bare module;
- `tests/test_learning_benchmark.py` and `tests/test_subject_topic_quality.py` import the same source path as `tests.subject_topic_benchmark`.

These are distinct Python module names for the same physical path. The source review establishes the dual spellings; runtime duplicate module objects have not been directly inspected and remain a HIGH-confidence static risk, not a runtime observation.

## 2. Evidence snapshot

Pinned source facts:
- complete tree: 208 blobs, 134 Python files, 64 `tests/test*.py` files and two frontend test files;
- main unittest run: 655 successful cases from 63 module identities;
- source test count: 455 static methods + 200 EX14 dynamic methods;
- five module-level free functions remain uncollected by unittest;
- Node unit test: 10 cases; Playwright E2E: 2 cases;
- main workflow Python 3.12; engine-dependency audit workflow Python 3.13.

Relevant source imports:

| Source | Line | Import spelling | Target source path |
|---|---:|---|---|
| `tests/test_subject_topic_benchmark.py` | 3 | `from subject_topic_benchmark import assess_teaching_sequence` | `tests/subject_topic_benchmark.py` |
| `tests/test_learning_benchmark.py` | 4 | `from tests.subject_topic_benchmark import ...` | `tests/subject_topic_benchmark.py` |
| `tests/test_subject_topic_quality.py` | 5 | `from tests.subject_topic_benchmark import ...` | `tests/subject_topic_benchmark.py` |
| `tests/test_subject_topic_quality.py` | 23 | `from tests import subject_topic_benchmark` | `tests/subject_topic_benchmark.py` |
| `tests/subject_topic_benchmark.py` | 24 | `from benchmark_checkpoint import ...` | `tests/benchmark_checkpoint.py` |
| `tests/test_benchmark_checkpoint.py` | 6 | `from benchmark_checkpoint import ...` | `tests/benchmark_checkpoint.py` |

Source blob SHAs:
- `tests/test_subject_topic_benchmark.py`: `06be7a113f292e949ed9ee06eea8062cb640bf1d`;
- `tests/test_learning_benchmark.py`: `748e95ba297d92f2d274797a2a5a6b681283fbfc`;
- `tests/test_subject_topic_quality.py`: `e84a5f7f0acdb9e56430859550440be8adbfb64e`;
- `tests/subject_topic_benchmark.py`: `cbd71e4fd7eee5772a09526ad1afa6245e0dc4dc`;
- `tests/test_benchmark_checkpoint.py`: `b6ac561c5a63e1684bf6b2acc056e6580eaf3cec`;
- `tests/benchmark_checkpoint.py`: `77c0bc4d2916dce3987e6677139add339dfd259a`.

## 3. Module identity collision model

### 3.1 Source identity

`SourceIdentity = repository + commit + path + blob_sha + source_span + semantic_test_name`

This remains stable only for the exact source version. A changed blob creates a new source identity even if the test name remains the same.

### 3.2 Module identity

`ModuleIdentity = source_identity + module_name + search_root_profile + import_mode`

The same path may have:
- bare module name `subject_topic_benchmark`;
- package-qualified name `tests.subject_topic_benchmark`.

Python caches imported modules by module name in `sys.modules`. Different keys can represent distinct module objects even when their `__file__` values point to the same path. A source-level dual spelling is therefore a module identity collision candidate.

### 3.3 Invocation identity

`InvocationIdentity = workflow_run + job + attempt + runner + runtime_version + command + working_directory + search_root_profile`

A single source test may run more than once across:
- main unit-tests job;
- optional adapter smoke job;
- explicit module invocation;
- Python 3.12 versus Python 3.13;
- retry/attempt.

Those are separate executions, not automatically duplicate bugs. The receipt must preserve their environment and purpose.

### 3.4 Test execution identity

`TestExecutionIdentity = SourceIdentity + ModuleIdentity + InvocationIdentity + runtime_test_id`

For EX14 generated tests, runtime test ID maps to a template source identity. For subTests, the subtest identity is a child record of the parent TestCase, not a separate TestExecutionIdentity counted in `testsRun`.

## 4. Confirmed and potential alias risks

| Risk ID | Source pattern | Classification | Potential effect | Required evidence |
|---|---|---|---|---|
| MOD032 | `subject_topic_benchmark` vs `tests.subject_topic_benchmark` | HIGH static alias risk | same file imported twice under different module keys; duplicate globals/caches/functions | runtime receipt of module name and `__file__` |
| MOD033 | bare `benchmark_checkpoint` imported by two test modules | LOW current alias risk | shared module state under one bare name; alternate package alias would duplicate it | search for any `tests.benchmark_checkpoint` import |
| MOD034 | `scripts.audit_engine_dependencies` imported by tests and script-executed as `__main__` in a separate workflow process | EXPECTED cross-process identity split | source executes once per process; not same-process duplicate | job/process invocation receipt |
| MOD035 | `tests.test_engine_dependency_audit` in discovery and explicit package invocation | EXPECTED cross-job identity split | same source test runs in different workflows/Python versions | separate workflow/job receipts |
| MOD036 | `src.ai_engine` relative imports with absolute fallback | CONDITIONAL alias risk | alternate `sys.path` could allow bare alias spelling | actual runtime module-name capture |
| MOD037 | `api.index` via `from api import index` and `from api.index import app` | SAME package module identity expected | not a duplicate if both resolve to `api.index` | runtime import map if required |

The first risk is the only same-process dual module spelling directly evidenced in the current test source. No runtime module-object identity was inspected in this documentation-only batch.

## 5. unittest discovery context

Main workflow command:
`python -m unittest discover -s tests -v`

The command uses `tests` as the start directory and does not pass an explicit top-level directory. The historical log confirms test module IDs such as `test_subject_topic_benchmark`, consistent with top-level test module imports.

The same process can then resolve:
- a bare `subject_topic_benchmark` because the tests start directory is on the import path;
- a package-qualified `tests.subject_topic_benchmark` because the repository root exposes the regular `tests` package.

This is why the source spellings deserve an alias finding. The actual module objects and their globals remain to be captured in a runtime receipt.

Official Python 3.12 discovery documentation explains that test discovery imports modules by package name, and that the top-level directory controls that package name:
- [Python 3.12 unittest Test Discovery](https://docs.python.org/3.12/library/unittest.html#test-discovery).

## 6. Cross-workflow repeated execution

The engine-dependency audit workflow contains explicit invocations:
- `tests.test_engine_dependency_audit`;
- science-core matrix: `tests.test_engine_input_contracts`, `tests.test_symbolic_math_executor`, `tests.test_statistics_probability`, `tests.test_subject_engine_capability_matrix`;
- chemistry matrix: `tests.test_chemistry_optional_adapters`;
- language-NLP matrix: `tests.test_engine_edge_cases`.

These modules are also part of the main `unittest discover -s tests` source set. If both workflows run for a change, those test source identities may be executed more than once under different environments. This is intentional matrix coverage when the job is explicitly testing a different Python version or optional dependency profile.

Do not collapse:
- Python 3.12 main suite;
- Python 3.13 dependency audit;
- optional dependency matrix;
- manual Groq benchmark;
- Node unit suite;
- Playwright browser suite;
- migration validation.

A source test can have multiple legitimate execution receipts. Duplicate detection must compare the full InvocationIdentity, not only file path and method name.

## 7. Inventory drift event taxonomy

Every new commit is compared with the previous source inventory and workflow configuration.

| Finding | Trigger | Required action |
|---|---|---|
| INVDRIFT001 | test file added | create new source inventory records; verify discovery |
| INVDRIFT002 | test file deleted | mark prior records removed; verify no stale receipt |
| INVDRIFT003 | file renamed/moved | treat as delete+add until blob and source-span mapping is reviewed |
| INVDRIFT004 | TestCase class added/removed/renamed | update class/method identity set |
| INVDRIFT005 | test method added/removed/renamed | update source inventory and expected IDs |
| INVDRIFT006 | module-level test function added | verify runner collection support |
| INVDRIFT007 | dynamic template loop bound changed | update template expansion count and generated ID expectation |
| INVDRIFT008 | dynamic template call count/body changed | invalidate old template proof |
| INVDRIFT009 | subTest loop/domain changed | update child-family metadata, not TestCase count unless parent method changes |
| INVDRIFT010 | import spelling/search root changed | recompute module identity graph |
| INVDRIFT011 | discovery command/pattern changed | invalidate collection receipt compatibility |
| INVDRIFT012 | Python/Node/Playwright runtime changed | create new environment identity |
| INVDRIFT013 | workflow job added/removed | update runner manifest and receipt matrix |
| INVDRIFT014 | optional dependency matrix changed | update environment coverage expectations |
| INVDRIFT015 | frontend test file added/removed | update Node/Playwright source inventory |

A Git rename detector is heuristic. If a path disappears and another appears, do not automatically preserve identity solely because the file contents look similar.

## 8. Duplicate execution rules

- Same `TestExecutionIdentity` started twice in one execution receipt: DUPLICATE_START finding.
- Same source path imported under two module names in one process: MODULE_ALIAS_COLLISION finding.
- Same source test executed in two different jobs or runtime versions: separate receipts, not a duplicate error by default.
- Same test retried in a new workflow attempt: new InvocationIdentity; preserve retry relation.
- Same generated EX14 template method name colliding with another generated method: DYNAMIC_TEST_ID_COLLISION.
- Same physical benchmark script imported as a module and run as `__main__` in separate processes: separate process identities; not automatically an error.
- Same source test appears in unittest and pytest runs: distinct runner receipts; do not add the results into one suite count without explicit cross-runner aggregation rules.
- A test file matched by a discovery pattern but contributing no collected cases: SOURCE_FILE_WITH_ZERO_COLLECTED_TESTS; require a documented reason.

## 9. Cross-runner count boundaries

Current source and historical receipts:

| Runner | Source scope | Historical count | Aggregation rule |
|---|---|---:|---|
| Python unittest | 63 modules, 455 static methods + 200 generated | 655 | Python unittest count only |
| Python module-level free functions | one module, five functions | 0 collected | separate uncollected count |
| Node `node:test` | one `.mjs` file | 10 | Node count only |
| Playwright | one `.spec.ts` file | 2 | E2E count only |
| PostgreSQL migration probe | workflow inline script | one probe job | migration validation, not unit test count |
| Groq topic benchmark | benchmark script | skipped in push run | benchmark status, not test count |

The combined 667 historical test cases across Python, Node and Playwright are not one homogeneous suite. The five uncollected functions are not included in that number. Migration and benchmark jobs are tracked separately.

## 10. Completeness gate

A test manifest can be COMPLETE only when:
- the source path set matches the pinned Git tree;
- every test declaration has a source identity and test kind;
- dynamic templates have exact expansion metadata;
- every module-level function has a supported collection state;
- every discovered test ID maps to a source record or explicit synthetic loader record;
- no duplicate module identity or duplicate execution is silently collapsed;
- all workflow jobs and runtime versions are separately represented;
- every expected source record is collected, explicitly NOT_COLLECTED with reason, or explicitly excluded by policy;
- every execution start has one terminal outcome;
- inventory/collection/execution digests bind to the same commit/tree.

## 11. Acceptance checks for future runtime receipts

- [ ] Record both module name and resolved source path for every imported test module.
- [ ] Detect one source path loaded under multiple module names in the same process.
- [ ] Preserve same-source tests across separate workflow jobs as separate receipts.
- [ ] Compare collected test IDs against the source inventory.
- [ ] Detect generated test ID collisions and template expansion drift.
- [ ] Preserve the five module-level functions as uncollected until a framework decision is implemented.
- [ ] Keep subTest events separate from TestCase counts.
- [ ] Keep Python, Node, Playwright, migration and benchmark counts separate.
- [ ] Do not execute tests or application modules in the PR0 static parser.

## 12. Findings

- **MOD032:** bare/package-qualified benchmark module imports create a source-proven alias collision candidate.
- **MOD033:** benchmark checkpoint uses one bare module spelling across test and benchmark code; no alternate spelling currently found.
- **MOD034:** audit script import and `__main__` execution are separate-process contexts.
- **MOD035:** optional adapter workflows may repeat selected test modules under Python 3.13; separate receipts required.
- **INVDRIFT001–015:** source/workflow/test discovery drift taxonomy defined.
- **DUP001–007:** duplicate module identity, duplicate test starts, dynamic ID collisions and legitimate cross-job repeats must be distinguished.

## 13. Current status and authorization

- Test identity, module identity, invocation identity and execution identity are formally separated.
- One same-process alias risk is source-proven but not runtime-confirmed.
- Cross-workflow repeated test execution is defined as separate environment coverage, not automatically duplication.
- Inventory drift findings and completeness gates are specified.
- No tests, fixtures, runtime probes, parser, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 14. Next batch

**Batch 351 — PR0 Module Alias Runtime-Proof Design and Import-Mode-Safe Test Manifest.**

- Define a read-only runtime proof that can detect the same source path loaded under multiple module names without mutating imports.
- Specify how to compare `module.__file__`, `module.__spec__.name`, `sys.modules` keys and canonical path identity.
- Analyze safe remediation patterns for bare/package-qualified test imports without applying them.
- Define import-mode-specific test manifest fixtures and collision acceptance criteria.
- Documentation-only; no runtime probe, tests, fixtures, parser, workflow, source, dependencies, merge or deployment changes.
