# D-01 G1 Baseline Test Risk, Optional-Dependency Environment Matrix and CI Gap Closure Plan — Batch 455

**Document ID:** MINDLOOM-ARCH-460  
**Research batch:** 455  
**Status:** IN_RESEARCH / DRAFT — dependency-tier and CI gap design; no test execution or workflow change  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–459  
**Decision:** G1 remains READY FOR OWNER REVIEW; implementation not authorized

---

## 1. Executive result

The CI audit shows the main unit-test job installs both root requirements and the optional science-core group. Therefore the main CI environment is not a reliable natural reproduction of a deployment where NumPy/SymPy are absent.

G1 must prove fail-closed behavior in three distinct ways:
1. **Normal environment:** validator callable but API authorization false; graph still downgrades.
2. **Dependency absence:** graph_spec import fails because NumPy and/or SymPy is missing; normalizer import succeeds and graph downgrades.
3. **Validator failure:** callable validator returns invalid/empty output or raises; graph downgrades.

The existing direct graph-handler test in `tests/test_engine_registry.py` is an internal graph diagnostic and may require both optional dependencies. It should run in the existing science-core-enabled CI job, but must not be used as a G1 API-readiness test.

No workflow change is required. A root-only test subset can be run manually in a clean environment after implementation approval, while the isolated subprocess test provides deterministic import-failure coverage in the existing CI job.

## 2. Dependency declaration facts

- Root `requirements.txt` does not declare NumPy or SymPy.
- `requirements-optional/science-core.txt` declares the optional science stack, including NumPy and SymPy.
- `src/engines/graph_spec.py` imports both NumPy and SymPy.
- `src/ai_engine.py` catches the optional graph_spec import failure and sets `_clean_expr = None`.
- `src/engines/engine_registry.py` registers the graph handler with lazy imports; direct graph execution loads graph_lesson only when called.
- The core CI job installs the science-core group.
- The dependency audit contract job installs root requirements only but does not run the G1 API test module.

These facts establish the dependency-tier test design. They do not establish the exact dependency set installed in a live Render/Vercel deployment.

## 3. Optional dependency matrix

| Tier | NumPy | SymPy | graph_spec import | _clean_expr | G1 expected |
|---|---:|---:|---|---|---|
| T0 root-only | absent | absent | fails | None | graph denied |
| T1 partial-A | present | absent | fails | None | graph denied |
| T2 partial-B | absent | present | fails | None | graph denied |
| T3 science-core | present | present | succeeds if package/runtime compatible | callable | graph denied by API authorization false |
| T4 validator returns None | any | any | callable test stub | callable returning None | graph denied |
| T5 validator returns empty/invalid | any | any | callable test stub | invalid result | graph denied |
| T6 validator raises | any | any | callable test stub | raises exception | graph denied |
| T7 explicit internal authorized unit branch | present | present or patched callable | callable | valid canonical expression | graph branch may be retained only in isolated unit test |

Key rule:
- T3 does not imply graph readiness.
- T7 is a unit test of the internal normalization branch, not permission for the public API.
- In T0–T2, even explicit internal authorization cannot bypass the required callable validator.

## 4. Test suite compatibility by environment

### 4.1 G1-focused tests in T0 root-only

Expected to run without NumPy/SymPy:
- `tests/test_lesson_graph_normalization_safety.py` — use patched validator callable for explicit axis-bound branch tests; default-deny cases require no optional package.
- `tests/test_api_graph_fail_closed.py` — route sanitization, planner/orchestrator, AI fallback, response status and persistence tests; do not invoke graph handler.
- `tests/test_assessment_generation_limits.py` — assessment prompt projection and rate limits.
- `tests/test_teaching_sequence_contract.py` — text/math normalization.
- `tests/test_engine_lesson_context.py` — non-graph API context and route identity.
- `tests/test_student_access_boundaries.py`.
- `tests/test_lesson_voice_failure_isolation.py`.
- `tests/test_vercel_api.py`.
- `tests/test_vercel_entrypoint.py`.

The focused G1 subset must not run `tests/test_engine_registry.py::test_executes_graph_engine` in T0 because that test intentionally exercises the direct graph handler and requires its optional dependencies.

### 4.2 Full core CI in T3

The core workflow installs science-core and runs all tests via unittest discovery. The direct graph-handler test and other science-core tests run in this environment.

G1 acceptance still requires:
- public API graph handler spy remains uncalled;
- AI normalizer denies graph by default;
- no graph draw in lesson output.

A passing direct graph-handler test is expected internal functionality and does not contradict public API denial.

### 4.3 Partial dependency tiers

T1/T2 are best tested with an isolated child process whose import blocker selectively denies the missing package. Do not install or uninstall dependencies in the shared CI runner during a test.

Each child process should:
- block only the targeted import;
- import `src.ai_engine` and `api.index` if API import remains dependency-safe;
- assert the app/normalizer imports;
- assert `_clean_expr is None`;
- call default normalizer on a valid-looking graph draw;
- assert text fallback;
- exit with bounded output and timeout.

## 5. Direct graph-handler test separation

`tests/test_engine_registry.py` contains a direct graph-engine execution test. It proves the internal handler works in an environment with the required packages.

G1 must not:
- delete the test;
- change it to a skip;
- make it assert public API denial;
- use its successful output as a graph readiness proof.

Test placement:
- T3 science-core environment: direct graph handler test may run as part of the full core suite.
- T0 root-only environment: omit that one direct graph execution test from the focused G1 subset; still run the rest of the G1 tests.
- G1 public API tests use a spy that fails if graph handler is invoked.

## 6. Root-only pre/post verification procedure

This is a future manual procedure, not executed now.

Create a clean isolated environment. On Linux/macOS:

```bash
python -m venv .venv-g1-root-only
PY=.venv-g1-root-only/bin/python
$PY -m pip install -r requirements.txt httpx
$PY -m unittest tests.test_lesson_graph_normalization_safety -v
$PY -m unittest tests.test_api_graph_fail_closed -v
$PY -m unittest tests.test_assessment_generation_limits -v
$PY -m unittest tests.test_teaching_sequence_contract -v
$PY -m unittest tests.test_engine_lesson_context -v
$PY -m unittest tests.test_student_access_boundaries tests.test_lesson_voice_failure_isolation -v
$PY -m unittest tests.test_vercel_api tests.test_vercel_entrypoint -v
```

On Windows PowerShell:

```powershell
py -3.12 -m venv .venv-g1-root-only
$py = '.venv-g1-root-only\Scripts\python.exe'
& $py -m pip install -r requirements.txt httpx
& $py -m unittest tests.test_lesson_graph_normalization_safety -v
& $py -m unittest tests.test_api_graph_fail_closed -v
& $py -m unittest tests.test_assessment_generation_limits -v
& $py -m unittest tests.test_teaching_sequence_contract -v
& $py -m unittest tests.test_engine_lesson_context -v
& $py -m unittest tests.test_student_access_boundaries tests.test_lesson_voice_failure_isolation -v
& $py -m unittest tests.test_vercel_api tests.test_vercel_entrypoint -v
```

Use the isolated interpreter for every command; do not fall back to the globally activated Python environment. The commands are planned only; no environment was created or tests run in this batch.

## 7. CI gap closure plan without workflow changes

The existing core workflow is sufficient for G1 collection:
- new module path matches tests/test_*.py;
- unittest.TestCase class and test_ methods are discovered;
- existing assessment test module is already in discovery;
- full suite runs on PR to main.

The missing-dependency behavior is covered by G1-09's subprocess import blocker. Therefore:
- no new workflow job is required for G1;
- no workflow path filter change is required;
- no pytest dependency is required;
- no optional package should be added to root requirements.

If a future owner wants a permanent root-only CI matrix, that is a separate CI architecture change requiring separate approval.

## 8. Baseline execution evidence status

| Evidence | Current state |
|---|---|
| Workflow source inspection | completed |
| unittest discovery command identified | completed |
| G1 module collection prediction | statically verified |
| New G1 module exists | no |
| Pre-change focused tests run | no |
| Root-only environment created | no |
| T0/T1/T2 subprocess tests run | no |
| T3 full core CI run | no |
| Post-change test results | no implementation exists |

Do not state "all tests pass" or "CI verified" based on this static audit.

## 9. Acceptance checklist

- [ ] G1 default-deny tests run in T0–T3.
- [ ] T1/T2 partial import failures are tested in isolated subprocesses.
- [ ] T3 valid optional dependencies do not authorize graph.
- [ ] T7 explicit authorization is restricted to internal normalization unit tests.
- [ ] Direct graph-handler test remains a separate T3 internal test.
- [ ] Root-only focused suite excludes only tests that actually require graph computation.
- [ ] API import and normalizer import succeed without NumPy/SymPy.
- [ ] New API module is collected by unittest discovery.
- [ ] No workflow change, dependency change or test execution occurred in this batch.

## 10. Next research batch

**Next Batch 456 — D-01 G1 Test Fixture Design, Real AIEngine Normalization Integration and Safe API Test Harness.**

- Design the deterministic fake completion client required to exercise the real AIEngine.generate_lesson normalization path.
- Verify how current AIEngine generation retries, token budgets, response parsing and validation interact with the new default-false parameter.
- Define safe test seams for _create_lesson without bypassing the actual normalizer.
- Ensure no test requires a live provider or synthetic successful graph result.
- Documentation-only; no source, tests, fixtures, dependencies, CI or deployment changes.
