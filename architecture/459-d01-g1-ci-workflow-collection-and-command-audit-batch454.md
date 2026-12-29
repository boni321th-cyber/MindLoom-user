# D-01 G1 CI Workflow Collection Audit and Test Execution Command Verification — Batch 454

**Document ID:** MINDLOOM-ARCH-459  
**Research batch:** 454  
**Status:** IN_RESEARCH / DRAFT — static CI workflow audit; no tests run and no workflow changes made  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–458  
**Decision:** G1 CI collection path is statically verified; runtime evidence remains pending implementation

---

## 1. Executive result

The pinned repository has two relevant GitHub Actions workflows:

- `.github/workflows/mindloom-tests.yml` runs the complete Python unittest discovery command, frontend voice tests, Playwright E2E and Next.js build for pull requests to main and selected push branches.
- `.github/workflows/engine-dependency-audit.yml` runs dependency contract checks and optional adapter smoke matrices; it is triggered by test-file changes and selected source/dependency paths.

The proposed new file `tests/test_api_graph_fail_closed.py` will be collected by the core workflow if it:
- uses the `test_*.py` filename pattern;
- defines tests in `unittest.TestCase` classes;
- uses `test_*` methods;
- does not rely on pytest fixtures or module-level test functions.

The existing normalization and assessment test files are also within `unittest discover -s tests -v` scope.

**Important environment fact:** the core unit-test job installs both root requirements and `requirements-optional/science-core.txt`, so NumPy/SymPy are present in that job. G1's missing-import case must therefore use the isolated subprocess test defined in Batch 444; it cannot rely on the default CI job naturally lacking those packages.

This is a static workflow/collection audit only. No workflow, source, tests or runtime execution was changed.

## 2. Workflow inventory

| Workflow | Blob SHA | Trigger | Python/runtime |
|---|---|---|---|
| `.github/workflows/mindloom-tests.yml` | `3e0199e343747893346564d20b847d38127bf20b` | PR to main; push main, work/**, vercel-native-migration; workflow_dispatch | Python 3.12, Node 22, Chromium |
| `.github/workflows/engine-dependency-audit.yml` | `688c8f23cd1b8a0296d63dfbbb82e0487b03f478` | push main with selected paths; PR with selected paths; workflow_dispatch | Python 3.12 and 3.13 matrices |

The documentation branch `docs/mindloom-architecture-plan` is not listed in the core workflow push branch filter. A PR to main would trigger the core workflow; a documentation-only push to this branch does not.

## 3. Core workflow: mindloom-tests.yml

### 3.1 Python unit-test job

Install command:

```bash
python -m pip install -r requirements.txt -r requirements-optional/science-core.txt pypdf httpx
```

Python:
- 3.12 on ubuntu-latest.

API route preflight:
- imports `api.index.app`;
- checks a required subset of FastAPI paths, including `/api/lesson`, voice, progress and assessment routes.

Test command:

```bash
python -m unittest discover -s tests -v
```

Collection implications:
- `tests/test_lesson_graph_normalization_safety.py`: collected.
- `tests/test_assessment_generation_limits.py`: collected.
- `tests/test_api_graph_fail_closed.py`: collected if it uses the required filename and unittest class/method structure.
- `tests/test_engine_lesson_context.py`: collected unchanged.
- `tests/test_task_planner.py`, `tests/test_execution_plan_binding.py`, `tests/test_engine_registry.py`: collected.
- `tests/test_student_access_boundaries.py`, `tests/test_lesson_voice_failure_isolation.py`, `tests/test_vercel_api.py`, `tests/test_vercel_entrypoint.py`: collected.

### 3.2 unittest discovery limitations

The command uses unittest discovery, not pytest.

Therefore:
- `unittest.TestCase` methods are collected;
- ordinary module-level `def test_...` functions are not collected as pytest tests;
- pytest fixtures/markers are not interpreted;
- test modules must import cleanly during discovery;
- a syntax/import error in one module can fail discovery before G1 assertions run.

New G1 tests must use standard unittest only. Do not add pytest-style module-level functions.

### 3.3 Optional science dependencies

The core unit job installs `requirements-optional/science-core.txt`, which includes the optional scientific stack used by graph_spec. Therefore:
- _clean_expr is likely importable in this job when installation succeeds;
- G1-01–08 must still test patched missing/raising validator states;
- G1-09 must use the isolated subprocess import blocker to prove the optional import failure path;
- no test should assume the main CI environment has no NumPy/SymPy.

This job does not establish that production Render/Vercel has the optional science group installed.

### 3.4 Migration validation

The core workflow has a separate PostgreSQL 17 service job validating the voice-job ownership migration. It does not run the G1 lesson-content schema or apply a new migration.

G1 has no migration; do not modify this job.

### 3.5 Live topic benchmark

The `topic-benchmark` job runs only on `workflow_dispatch` and requires a Groq API key. It is not part of normal pull-request/push unit validation.

Do not dispatch this live benchmark to validate G1. It is unrelated to fail-closed route/normalizer correctness and can consume provider quota.

### 3.6 Frontend test/build job

The core workflow runs:
- `npm install`;
- `npm run test:voice`;
- Playwright Chromium installation;
- `npm run test:e2e`;
- `npm run build`.

G1 has no frontend file changes. These checks still run on a PR to main and serve as broad regression coverage, but no frontend modification is needed.

## 4. Engine dependency audit workflow

### 4.1 Contract-audit job

- Python 3.12 and 3.13 matrix.
- Installs root `requirements.txt` only.
- Runs `scripts/audit_engine_dependencies.py`.
- Runs `python -m unittest tests.test_engine_dependency_audit -v`.

This job does not run the new G1 API test module.

### 4.2 Optional-adapter smoke matrix

The workflow's matrix includes:
- science-core on Python 3.12 and 3.13;
- chemistry on Python 3.12 and 3.13;
- language-NLP on Python 3.12 and 3.13.

Science-core mapped tests include:
- `tests.test_engine_input_contracts`;
- `tests.test_symbolic_math_executor`;
- `tests.test_statistics_probability`;
- `tests.test_subject_engine_capability_matrix`.

The G1 API graph fail-closed module is not part of this optional-adapter smoke list. The main core workflow remains its collection/execution path.

### 4.3 Trigger-path implication

The dependency workflow's pull-request path filter includes `tests/**`, so a G1 PR that includes the approved test changes triggers it. The core workflow independently triggers for any PR targeting main.

The G1 source files `src/ai_engine.py` and `api/index.py` are not individually listed in the dependency workflow's path filter, but the approved test-file changes are sufficient to trigger that workflow on a PR.

Do not modify workflow path filters as part of G1.

## 5. G1 test collection matrix

| Test module | Core unittest discovery | Dependency audit contract job | Optional smoke matrix |
|---|---:|---:|---:|
| test_lesson_graph_normalization_safety.py | yes | no | no |
| test_api_graph_fail_closed.py (new) | yes if unittest pattern followed | no | no |
| test_assessment_generation_limits.py | yes | no | no |
| test_engine_lesson_context.py | yes | no | no |
| test_teaching_sequence_contract.py | yes | no | no |
| test_task_planner.py | yes | no | no |
| test_execution_plan_binding.py | yes | no | no |
| test_engine_registry.py | yes | no | no |
| test_student_access_boundaries.py | yes | no | no |
| test_lesson_voice_failure_isolation.py | yes | no | no |
| test_vercel_api.py | yes | no | no |
| test_vercel_entrypoint.py | yes | no | no |
| test_engine_input_contracts.py | yes | no | yes |
| test_subject_engine_capability_matrix.py | yes | no | yes |

"yes" is based on static command/path analysis, not a completed CI run.

## 6. Required G1 test module shape

The new file must use this structure:

```python
import unittest

class APIGraphFailClosedTests(unittest.TestCase):
    def test_graph_request_is_removed_from_execution_route(self):
        ...

    def test_planner_and_orchestrator_receive_same_sanitized_route(self):
        ...

    def test_graph_handler_is_never_called_by_public_lesson_api(self):
        ...
```

Rules:
- no pytest dependency;
- no module-level test functions;
- no external provider credentials;
- no live Supabase/network call;
- use `unittest.mock.patch` context managers and cleanup;
- keep test data deterministic;
- do not generate graph coordinates or fake successful graph output.

## 7. Recommended verification commands after implementation approval

Focused:

```bash
python -m unittest tests.test_lesson_graph_normalization_safety -v
python -m unittest tests.test_api_graph_fail_closed -v
python -m unittest tests.test_assessment_generation_limits -v
python -m unittest tests.test_engine_lesson_context -v
python -m unittest tests.test_teaching_sequence_contract -v
python -m unittest tests.test_task_planner tests.test_execution_plan_binding tests.test_engine_registry -v
python -m unittest tests.test_student_access_boundaries tests.test_lesson_voice_failure_isolation -v
python -m unittest tests.test_vercel_api tests.test_vercel_entrypoint -v
```

Full CI-equivalent Python command:

```bash
python -m unittest discover -s tests -v
```

These are recommended commands only; none has been executed in this batch.

## 8. CI evidence requirements

A future G1 implementation record must include:
- exact PR head commit;
- exact workflow run IDs;
- unit-tests job result and collected test count;
- Python 3.12 version;
- pip installation success and dependency versions;
- exact new G1 test module collection evidence;
- full unittest result;
- frontend E2E/build results (even if frontend untouched);
- dependency-audit workflow result;
- confirmation that the live topic benchmark was not dispatched for G1.

Do not report a static collection audit as a passing test run.

## 9. Open CI risks

1. The core unit job installs optional science-core, so T0 dependency-free behavior is not exercised in the main test process; G1-09 subprocess isolation covers import denial.
2. The dependency audit contract job installs only root requirements but does not run G1 tests.
3. The proposed new API test file does not exist yet and therefore has not been collected.
4. No workflow run or test count was observed in this research batch.
5. A test module that uses pytest-style functions will silently contribute no tests to unittest discovery unless another runner is added; do not rely on that.

## 10. Acceptance checklist

- [ ] Core workflow and dependency audit workflow exact SHAs are recorded.
- [ ] Core unittest command and Python version are recorded.
- [ ] All proposed G1 modules match unittest discovery conventions.
- [ ] New API test module uses TestCase classes and test_ methods.
- [ ] Missing optional graph import is tested in a subprocess.
- [ ] No workflow change is needed for G1.
- [ ] No live topic benchmark is dispatched for G1.
- [ ] Static audit is not misrepresented as test execution.
- [ ] No source, tests, CI, frontend, dependencies, migration or deployment changes made.

## 11. Next research batch

**Next Batch 455 — D-01 G1 Baseline Test Risk, Optional-Dependency Environment Matrix and CI Gap Closure Plan.**

- Compare the main CI dependency environment with root-only and optional science-core environments.
- Determine which existing tests fail or skip when graph dependencies are absent.
- Define a non-live, non-network validation path for G1 under root-only dependencies.
- Clarify whether a test runner gap requires a separate CI proposal or can be handled entirely by test design.
- Documentation-only; no test execution, workflow edit, source change or dependency change.
