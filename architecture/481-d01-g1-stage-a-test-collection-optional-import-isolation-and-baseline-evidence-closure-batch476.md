# D-01 G1 Stage-A Test Collection, Optional-Import Isolation and Baseline Regression Evidence Closure — Batch 476

**Document ID:** MINDLOOM-ARCH-481  
**Research batch:** 476  
**Status:** IN_RESEARCH / DRAFT — test collection and isolation design; no test execution or fixture creation  
**Application baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 459, 461–480  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

G1-A can be tested within the existing unittest workflow without adding a runner, dependency or CI job. The current target test module already uses a `unittest.TestCase` class and is collected by the repository's existing command.

The optional-import proof must run in a fresh child process because the parent test module imports `src.ai_engine` at module load and caches the cleaner reference. A parent-process monkeypatch to `_clean_expr=None` proves the normalizer's missing-validator branch but does not prove the import boundary.

The stage evidence must also distinguish:
- collected unittest methods;
- uncollected module-level legacy test functions;
- isolated child-process assertions;
- unchanged teaching-sequence regression tests;
- the full-suite CI result.

No test was run and no fixture or implementation was created.

## 2. Test collection contract

Current core CI command:
`python -m unittest discover -s tests -v`.

G1-A target:
`tests/test_lesson_graph_normalization_safety.py`.

Collection requirements:
- module imports without side effects that require credentials/network;
- test class inherits `unittest.TestCase`;
- every canonical case is represented by a `test_*` method or a documented stable subTest ID;
- no module-level pytest-style functions are counted as unittest tests;
- no dependency on pytest, plugin fixtures or a new runner;
- all tests are independently runnable;
- child process is created only by the NRM-009 test method.

### 2.1 Method count semantics

The existing graph-normalization file has four collected methods. G1-A should retain those four axis-boundary methods and add one clear test method per NRM-001–010. Additional validator-return negatives may be subtests under the strict validator test, but each subcase must have a stable assertion label.

A separate internal positive-control method may be added. Its presence does not replace any of NRM-001–010.

Do not state a final collected-method count until the implementation branch has been created and unittest discovery has actually run. The design count is not execution evidence.

### 2.2 Existing module-level functions

- `tests/test_ai_engine_generation_retry.py`: six module-level test functions, not collected by the current unittest command; four normalizer call expressions use text draws.
- `tests/test_model_output_budgets.py`: four module-level test functions, not collected by the current unittest command; no normalizer call.
- These functions must not be included in `tests_run`, pass counts or CI coverage claims.
- Converting them to unittest methods or changing the runner is outside G1-A.

## 3. NRM-009 child-process isolation contract

### 3.1 Why a child process is required

At test-module import, `from src.ai_engine import AIEngine` imports the AIEngine module. The module attempts to import `src.engines.graph_spec._clean` and stores the function in module-level `_clean_expr`. Changing that variable in the parent process cannot prove that a fresh interpreter handles an import failure safely.

NRM-009 must start a new interpreter before importing `src.ai_engine`.

### 3.2 Child-process setup

Recommended test procedure:
1. Create a fresh temporary working directory.
2. Construct a minimal child environment with the checked-out repository root as `PYTHONPATH`, user-site packages disabled and bytecode writes disabled.
3. Do not pass provider, Supabase or production credentials.
4. Run the exact current Python executable by absolute path.
5. Use the temporary directory as child `cwd`, ensuring no repository `.env` file is discovered from the working directory.
6. Insert a custom `MetaPathFinder` at the start of `sys.meta_path`.
7. The finder raises `ImportError` only for `src.engines.graph_spec` and its exact module target.
8. Import `src.ai_engine` after installing the finder.
9. Assert the module-level `_clean_expr` is `None`.
10. Build a minimal valid three-step lesson with one graph draw and valid sequence units.
11. Call `AIEngine._normalize(lesson, allow_graph_draw=True)`.
12. Assert the result exists and the graph draw is the exact text fallback with no graph-specific keys.
13. Exit with code zero only if all assertions pass.

### 3.3 Import blocker correctness

- The blocker must be installed before importing `src.ai_engine`.
- It must not block `src.ai_engine` or `src.ai_provider_policy`.
- It must not block unrelated standard-library imports.
- It must not rely on deleting modules from `sys.modules`; the child interpreter is already fresh.
- It must not import graph_spec before the blocker is installed.
- It must not execute the graph cleaner or load NumPy/SymPy as a fallback.
- The test must verify the actual `_clean_expr is None` state after import.

### 3.4 Process bounds and output

- Use a bounded timeout (design target: 10 seconds, subject to CI measurement).
- Capture stdout/stderr.
- Keep child output to a fixed pass/fail marker and short error category; do not print the raw lesson payload.
- On timeout, terminate/clean up the child and fail NRM-009.
- Assert the child exit code is zero.
- Do not accept a timeout, import error outside the intended target or malformed output as a pass.

### 3.5 Environment isolation nuance

The module has a dotenv loader path. The temporary working directory prevents accidental discovery of a repository `.env` file from the child cwd. The environment allowlist should retain only what is required to start Python and import the checked-out source.

The test should explicitly assert that provider/Supabase credential variables are absent. Do not dump environment values into logs.

## 4. Baseline and post-change test command matrix

| Run | Command | Purpose | Receipt status |
|---|---|---|---|
| B0 pre-change full baseline | `python -m unittest discover -s tests -v` | establish existing collection/result state | BASELINE_RECORDED |
| F-A focused | `python -m unittest tests.test_lesson_graph_normalization_safety -v` | NRM-001–010 and axis regression | PASS only after required cases pass |
| R-A sequence regression | `python -m unittest tests.test_teaching_sequence_contract -v` | prove math/text/sequence behavior unchanged | PASS only after all five existing methods pass |
| R-A full suite | `python -m unittest discover -s tests -v` | regression evidence on G1-A stage commit | PASS only with no unexplained regression |
| C-A CI unit-tests job | existing `mindloom-tests.yml` run on exact stage commit | configured full unittest command | CI receipt required |

The child-process import blocker runs inside NRM-009 in the focused/full suite. Do not create a separate manual shell test and count it as NRM-009 unless it is linked to the canonical case and exact test receipt.

## 5. Baseline comparison and failure classification

Before edits:
- record all discovered unittest methods;
- record all test failures/errors/skips and loader errors;
- record the exact source commit/tree and dependency tier;
- retain full stdout/stderr and digests.

After G1-A:
- compare test IDs and failure signatures against baseline;
- all new NRM-001–010 cases must pass;
- no required G1-A test may be skipped or expected-failure;
- existing sequence and other regression tests must not gain new failures;
- any pre-existing failure must match baseline identity/signature and be separately dispositioned;
- no test result may be inferred from a source-level function that unittest did not collect.

A baseline failure is not a G1 failure merely because it remains, but it must not be hidden. An unexplained change in a baseline failure is a regression blocker.

## 6. Exact assertion-to-collection map

| Canonical case | Expected test structure | Collection requirement |
|---|---|---|
| NRM-001 | class method | collected and pass |
| NRM-002 | class method | collected and pass |
| NRM-003 | class method | collected and pass |
| NRM-004 | class method | collected and pass |
| NRM-005 | class method | collected and pass |
| NRM-006 | class method | collected and pass |
| NRM-007 | class method | collected and pass |
| NRM-008 | class method | collected and pass |
| NRM-009 | class method launching fresh subprocess | collected; child exit/assertions pass |
| NRM-010 | class method | collected and pass |
| Existing four axis tests | class methods | collected and pass |
| Teaching sequence five tests | unchanged class methods | collected and pass |
| Generation retry module-level tests | module-level functions | not collected; not CI evidence |
| Model output budget module-level tests | module-level functions | not collected; not CI evidence |

If a canonical ID is represented by a subTest, record both the parent method name and subTest label. A single parent method with several subTests is not several unittest methods.

## 7. CI evidence requirements

For the exact stage commit, record:
- workflow file SHA;
- Actions run ID and attempt;
- event name/ref/commit SHA;
- unit-tests job result;
- unittest command and collection/result counts;
- migration-validation result, labelled disposable PostgreSQL;
- web-build result, labelled existing frontend CI;
- topic-benchmark state, expected not scheduled for normal work/** push;
- artifact names/digests.

G1-A test assertions must not call live providers, Supabase or external APIs. The full workflow may perform package installation and unrelated disposable PostgreSQL/frontend tasks; do not describe the entire workflow as network-free or database-free.

## 8. Stage-A closure criteria

G1-A is eligible for technical stage review only when:
- source diff is limited to `src/ai_engine.py` and `tests/test_lesson_graph_normalization_safety.py`;
- exact base/source blobs are recorded;
- NRM-001–010 are collected and pass;
- strict validator return negatives pass;
- internal positive control is separate;
- four axis tests pass using deterministic validator behavior;
- five teaching-sequence tests pass unchanged;
- NRM-009 proves fresh-process import failure;
- full suite has no unexplained new regression;
- CI unit-tests job is recorded on the exact stage commit;
- receipts and logs verify;
- independent diff/evidence review accepts the stage.

Stage-A closure does not authorize G1-B, PR creation, merge or deployment.

## 9. Current state and next batch

- No child process or test command was run by this research.
- No new test method or fixture was created.
- No source/test/CI/dependency changes were made.
- G1-A remains PENDING OWNER APPROVAL.

**Next Batch 477 — D-01 G1 Stage-A Test Oracle Independence and Fixture Minimality Audit.**

- Review every proposed NRM input/expected object for circularity and hidden dependence on the production cleaner.
- Define minimal valid lesson fixture and isolated child-process fixture without real user data.
- Verify axis/sequence expected values are independently authored.
- Specify exact assertion ownership and fixture digest boundaries.
- Documentation-only; no fixture file, source/test edit or test execution.
