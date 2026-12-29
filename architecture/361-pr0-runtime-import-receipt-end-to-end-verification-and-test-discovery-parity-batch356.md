# PR0 Runtime Import Receipt End-to-End Verification and Test-Discovery Parity Plan — Batch 356

**Document ID:** MINDLOOM-ARCH-361  
**Research batch:** 356  
**Status:** IN_RESEARCH / DRAFT — end-to-end verification protocol; no runtime probe or test command executed  
**Pinned repository baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Python source reference:** CPython v3.12.16  
**Parent:** Documents 351–355 and machine-readable test receipt contract (Batch 285)

---

## 1. Executive result

Batch 355 defines caller/path evidence. This batch defines a controlled experiment that can establish whether a future instrumented runner preserves the current unittest collection and execution behavior while producing an import receipt.

The experiment must not be treated as an ordinary parser test:
- test discovery imports repository-controlled test modules and executes module-level code;
- a runtime audit hook observes only the subset of import events described in Batch 354;
- caller-frame capture is optional and best-effort;
- the instrumented wrapper necessarily changes process bootstrap and may preload telemetry modules;
- a child process can alter its own Python-level receipt state, so the result is diagnostic evidence rather than a security attestation.

Recommended approach: build a dedicated launcher around the standard unittest TestProgram/TestLoader flow, install telemetry before discovery, call TestLoader.discover exactly once, preserve start/pattern/top-level arguments and verbosity, and compare its test IDs/results with the existing CLI in separate clean subprocesses. Do not switch the test import mode or rewrite test imports as part of this batch.

No runtime experiment was run and no source/workflow code was changed.

## 2. Existing workflow baseline

Pinned workflow:
- file: .github/workflows/mindloom-tests.yml;
- job: unit-tests;
- runtime selector: Python 3.12;
- command: python -m unittest discover -s tests -v;
- default discovery pattern: test*.py;
- implicit top-level directory: tests;
- current working directory: repository root;
- repository root enters sys.path from python -m startup;
- TestLoader inserts tests into sys.path when absent.

The workflow also has separate migration-validation, topic-benchmark and web-build jobs. The runtime import receipt experiment in this batch is scoped to the standard-library unit-tests process only. It must not run the live Groq benchmark, use GROQ_API_KEY or combine migration/web jobs into one receipt.

The current command is an exact baseline. Any wrapper that changes start directory, pattern, top-level directory, cwd, environment, Python flags or test ordering requires an explicit parity result.

## 3. Runner architecture options

### Option A — TestProgram-compatible launcher

A small trusted launcher invokes the standard unittest TestProgram with:
- module=None;
- argv equivalent to discover -s tests -v;
- a TestLoader subclass that wraps discover with before/after snapshots and delegates to super().discover exactly once;
- a TextTestRunner subclass using a result class that records the standard TestResult lifecycle;
- the same loader pattern, start directory, top-level directory and verbosity as the current CLI.

Advantages:
- preserves the standard TestProgram argument parsing and discovery call path;
- uses one loader/discovery call;
- can capture TestLoader.errors and the returned suite before execution;
- can capture TestResult hooks without parsing console output.

Risks:
- launcher bootstrap imports additional modules;
- subclassing/overriding TestLoader/TestProgram methods is a version-sensitive integration point;
- result-class customization must preserve TextTestRunner behavior;
- the wrapper is not byte-for-byte the same command as the original CLI.

### Option B — Direct TestLoader + TextTestRunner

The launcher explicitly:
1. constructs one TestLoader;
2. calls discover(start_dir, pattern, top_level_dir) once;
3. captures suite/test IDs and loader errors;
4. executes that exact suite with TextTestRunner at verbosity 2;
5. captures result lifecycle and after-execution snapshots.

Advantages:
- smaller and easier to audit;
- exact discovery parameters are visible in one place;
- no second discovery is required.

Risks:
- bypasses TestProgram CLI parsing and may differ in default handling;
- must manually preserve verbosity and runner defaults;
- can accidentally diverge from future workflow command changes.

### Decision

Option A is the preferred parity candidate because the current workflow is a TestProgram CLI invocation. Option B is an acceptable fallback only if a clean comparison proves identical discovery inputs, module names, test IDs, order, loader errors and outcomes.

Do not create a custom finder, loader wrapper or test import hook beyond the bounded TestLoader subclass used for phase snapshots.

## 4. Exact TestProgram and TestLoader parity

CPython 3.12.16 TestProgram parses the discover subcommand, sets start='.' and pattern='test*.py' defaults, applies CLI overrides, then calls loader.discover(self.start, self.pattern, self.top). The current command overrides start to tests, leaves pattern at test*.py and leaves top-level directory unset.

The receipt runner must therefore preserve:
- start_dir = tests;
- pattern = test*.py;
- top_level_dir = None at the call boundary, allowing TestLoader to apply its documented default;
- current working directory = repository root;
- default test name pattern = None;
- verbosity = 2;
- failfast = false;
- buffer = false;
- catchbreak = false;
- no extra test-name filters;
- default TestSuite ordering and loader behavior.

Do not normalize top_level_dir to repository root. That would change test module names from top-level test_* names to package-qualified tests.test_* names and would be an import-mode migration.

Official documentation explains that discovery imports test modules and derives module names from the top-level directory. CPython 3.12.16 source provides the exact TestProgram call path:
- https://docs.python.org/3.12/library/unittest.html#test-discovery
- https://github.com/python/cpython/blob/v3.12.16/Lib/unittest/main.py
- https://github.com/python/cpython/blob/v3.12.16/Lib/unittest/loader.py

## 5. Receipt lifecycle and phase boundaries

One process and one invocation identity must cover:
1. PROCESS_BOOTSTRAP;
2. HOOK_INSTALLATION_ATTEMPT;
3. HOOK_SENTINEL_VERIFICATION;
4. BEFORE_DISCOVERY;
5. DISCOVERY_RUNNING;
6. AFTER_DISCOVERY;
7. BEFORE_EXECUTION;
8. EXECUTION_RUNNING;
9. AFTER_EXECUTION;
10. BEFORE_SERIALIZATION;
11. CHILD_EXIT.

At each phase, capture only the fields needed for the receipt:
- ordered sys.path state and digest;
- sys.meta_path and sys.path_hooks type summaries;
- sys.path_importer_cache key summary;
- sys.modules snapshot reference/digest;
- loader errors;
- discovered test suite count and stable test IDs;
- test result lifecycle counts;
- import audit event sequence and overflow counters;
- process/runtime identity.

The hook must be installed before discovery if discovery imports are to be observed. The BEFORE_DISCOVERY snapshot is taken after harness bootstrap and hook installation, and must be labelled accordingly; it is not a pristine interpreter-startup snapshot.

## 6. Bootstrap perturbation and telemetry self-imports

An instrumented launcher imports unittest, its loader/runner, and telemetry support before discovery. These imports may:
- populate sys.modules earlier than the original CLI;
- turn imports that would have been cache misses into cache hits;
- add telemetry-only import events;
- alter the initial module snapshot.

Therefore:
- record harness bootstrap imports separately from target test imports;
- record the exact hook installation boundary;
- record telemetry dependency modules and their origin;
- do not claim full process-start import coverage;
- compare test discovery IDs/outcomes and path transitions independently from audit-event counts;
- do not attempt to remove preloaded modules from sys.modules to imitate a pristine process.

The import receipt should have coverage_start_phase=HOOK_CONFIRMED. Imports before this phase are out of scope, not absent.

## 7. Same-process runtime experiment

The future controlled probe should run in one disposable subprocess per experiment, with no production credentials or network access.

### 7.1 Pre-discovery

- capture process identity and exact Python build;
- install the non-raising audit hook;
- emit and verify the private sentinel;
- record hook installation status;
- capture BEFORE_DISCOVERY sys.path/sys.modules/finder snapshots;
- record exact TestProgram/TestLoader configuration.

### 7.2 Discovery

- invoke TestLoader.discover exactly once;
- preserve the current start/pattern/top-level values;
- capture loader.errors;
- enumerate the returned suite with bounded recursion;
- record stable test IDs and suite structure;
- capture AFTER_DISCOVERY path/module/finder snapshots;
- record every path delta without assuming its source caller.

### 7.3 Execution

- execute the same returned suite once;
- capture TestResult startTestRun/stopTestRun, startTest/stopTest, addSuccess, addFailure, addError, addSkip, addExpectedFailure, addUnexpectedSuccess and addSubTest callbacks;
- record interrupted/unstarted remainder if execution is stopped;
- capture AFTER_EXECUTION module/path snapshots;
- do not execute a second suite for telemetry.

Python's TestResult API exposes the standard lifecycle callbacks; the receipt must use these structured callbacks rather than parsing console output as the source of truth. See https://docs.python.org/3.12/library/unittest.html#unittest.TestResult.

## 8. Test suite enumeration and identity

### 8.1 Suite traversal

- traverse nested TestSuite objects in deterministic order;
- bound maximum suite depth and leaf count;
- record suite node type and child order;
- do not re-run discovery to count tests;
- do not invoke arbitrary helper functions from test modules to infer IDs;
- use the standard TestCase identity contract only where its method implementation is known;
- if a custom suite/test object prevents safe enumeration, record an unresolved suite node and block COMPLETE receipt status.

### 8.2 Test identity

For each leaf test:
- canonical module/class/method ID where safely available;
- test object class qualified name;
- suite path/order;
- discovery source module ID;
- source file origin if safely mapped;
- identity status: EXACT, PARTIAL or UNRESOLVED.

The same full test ID appearing twice is a duplicate suite entry unless an explicit suite policy allows it. A support module imported under two module names is not itself two discovered tests; module alias evidence and test-case identity are separate ledgers.

### 8.3 Discovery errors

Record:
- TestLoader.errors count;
- sanitized error class/message digest;
- corresponding _FailedTest leaf if present;
- whether discovery completed;
- whether any expected source path was skipped or rejected.

A non-empty loader error list prevents a COMPLETE test-discovery receipt even if some tests subsequently pass.

## 9. Test result reconciliation

Required counters:
- discovered_count;
- started_count;
- tests_run;
- success_count;
- failure_count;
- error_count;
- skipped_count;
- expected_failure_count;
- unexpected_success_count;
- subtest_failure_count;
- subtest_error_count;
- loader_error_count;
- interrupted_unstarted_count.

Invariants:
- discovered_count equals the number of leaf test instances in the returned suite;
- started_count cannot exceed discovered_count;
- tests_run equals the number of TestResult.startTest callbacks;
- final top-level outcome categories reconcile with tests_run;
- subtest outcomes are reported separately and do not inflate top-level test count;
- completed run has no unexplained unstarted remainder;
- any loader error is explicit and blocks COMPLETE receipt status;
- child exit code and TestResult.wasSuccessful() must agree with the final receipt status policy.

Do not assume tests_run always equals discovered_count: failfast, KeyboardInterrupt, process termination and custom suites can leave tests unstarted. Such cases require explicit interruption state.

## 10. Benchmark module alias verification

The future same-process receipt must inspect sys.modules after discovery and after execution for:
- subject_topic_benchmark;
- tests.subject_topic_benchmark.

For each key:
- key name;
- module object token, receipt-local only;
- __name__;
- __package__;
- __file__ normalized to repository-relative path;
- __spec__.name;
- __spec__.origin;
- loader type;
- module object identity grouping across keys.

Expected possible result:
- both keys exist;
- both origins map to tests/subject_topic_benchmark.py;
- objects are distinct;
- the module body has executed under each identity;
- duplicate repository-root sys.path entries may be visible.

This is an expected static candidate, not an observed runtime fact. If only one key exists, report the observed key and do not claim the alias was realized.

## 11. Path transition reconciliation

Expected framework transition:
- Python -m startup adds repository root to sys.path;
- TestLoader.discover inserts tests at index 0 when absent;
- ordinary directory discovery does not remove this inserted tests path.

Potential source transition:
- tests.subject_topic_benchmark module execution inserts repository root at index 0 unconditionally;
- a second module-name execution may insert another root entry;
- scripts.audit_engine_dependencies conditional insertion depends on whether root already exists in the process.

Receipt classifications:
- FRAMEWORK_DISCOVERY_INSERTION;
- STATIC_SOURCE_MUTATION_CANDIDATE;
- PATH_DELTA_OBSERVED;
- DUPLICATE_ROOT_ENTRY_OBSERVED;
- SOURCE_MUTATOR_NOT_ATTRIBUTED;
- PATH_STATE_UNCHANGED;
- PATH_STATE_UNRESOLVED.

Do not assign a path delta to a specific source line unless the evidence uniquely establishes that mutation. Audit event path digests bracket import activity but are not themselves mutation events.

## 12. Parent-side receipt verification

The parent process must independently verify:
- child exit code/signal and termination state;
- expected commit/tree and test-source-set digest;
- Python runtime/build identity;
- launcher/harness digest and exact invocation parameters;
- receipt schema version and duplicate-key policy;
- event sequence uniqueness and overflow/drop reconciliation;
- path snapshot and transition digests;
- module snapshot references and object-token consistency;
- suite count and test ID uniqueness policy;
- TestResult counters and outcome reconciliation;
- loader errors and interrupted remainder;
- stable test-result digest and execution-receipt digest;
- stdout/stderr size caps and log digests;
- no forbidden secret/path/source payload in the receipt.

A child-provided COMPLETE status is never accepted without recomputation. If child output is absent, malformed, oversized, mismatched or inconsistent with the process exit code, the parent marks the receipt FAILED/INTERRUPTED.

## 13. Receipt integrity levels

| Level | Claim | Requirements |
|---|---|---|
| Q0 STRUCTURE_VALID | receipt is well-formed | schema/size/duplicate-key validation |
| Q1 CONTENT_VERIFIED | internal digests and references reconcile | parent recomputation |
| Q2 PROCESS_BOUND | receipt matches observed child process and exit | supervisor identity, exit code and artifact digest |
| Q3 WORKFLOW_BOUND | receipt binds exact workflow/job/attempt/source snapshot | CI metadata and source digest |
| Q4 AUTHENTICATED | producer identity cryptographically authenticated | trusted signer/attestation, not currently implemented |

Initial PR0 can target Q0–Q3 only if the parent/supervisor can verify those claims. It must not claim Q4 or tamper-proof import monitoring.

## 14. Baseline parity experiment matrix

Run baseline and instrumented variants in separate clean subprocesses, same pinned source and environment:

| Dimension | Baseline | Instrumented acceptance |
|---|---|---|
| Python build | exact workflow runtime | identical |
| cwd | repository root | identical |
| command semantics | python -m unittest discover -s tests -v | TestProgram-equivalent args |
| start directory | tests | tests |
| pattern | test*.py | test*.py |
| top-level directory | implicit | implicit |
| discovered test IDs | reference | exact same ordered list |
| loader errors | reference | same count/classification |
| test outcomes | reference | same result categories |
| module names | normal CLI | no import-mode change |
| path transitions | not instrumented baseline | explicit receipt |
| audit events | not instrumented baseline | partial cache-miss telemetry |
| runtime module aliases | not available baseline | observed only if snapshots prove |
| console output | standard | may include additional receipt summary |

Parity fails if test IDs, order, loader errors, outcome categories or import module names change unexpectedly. Additional telemetry imports and the hook installation boundary must be documented as expected harness perturbations, not hidden.

Do not compare only total test count. Equal counts can conceal different module identities or omitted/replaced tests.

## 15. Failure states

- DISCOVERY_FAILED — loader raises or required discovery path is missing.
- DISCOVERY_PARTIAL — loader.errors non-empty or suite enumeration unresolved.
- HOOK_NOT_CONFIRMED — sentinel not observed.
- EVENT_CAPTURE_PARTIAL — event buffer overflow/callback error.
- PATH_RECEIPT_PARTIAL — phase snapshot missing or path digest invalid.
- MODULE_SNAPSHOT_PARTIAL — snapshot could not be safely enumerated.
- TEST_EXECUTION_FAILED — test failures/errors or nonzero child exit.
- TEST_EXECUTION_INTERRUPTED — child terminated before all expected work completed.
- RECEIPT_INTEGRITY_FAILED — parent validation/digest/reconciliation failed.
- PARITY_FAILED — instrumented runner changed discovery identity/order/outcomes.
- COMPLETE_DIAGNOSTIC — all declared telemetry gates pass, but receipt remains diagnostic and non-security-authoritative.

No failure state may be coerced to COMPLETE by changing a status string.

## 16. Acceptance vectors

- [ ] Standard CLI and TestProgram-compatible wrapper produce identical ordered test IDs.
- [ ] Both use one discovery call and one suite execution.
- [ ] Current start/pattern/top-level/cwd/runtime values are preserved.
- [ ] TestLoader.errors are recorded and reconcile with failed-test leaves.
- [ ] Suite traversal is bounded and deterministic.
- [ ] TestResult lifecycle counts reconcile exactly.
- [ ] Subtests do not inflate top-level test count.
- [ ] Interrupt/failfast states preserve unstarted remainder.
- [ ] Package-qualified and bare benchmark module keys are captured in one process.
- [ ] Module origin and object identity are separately represented.
- [ ] sys.path order and duplicate root entries are preserved.
- [ ] Audit hook coverage begins at an explicit phase and does not claim startup imports.
- [ ] Parent verifies child receipt independently.
- [ ] Child exit code, result status and receipt status agree.
- [ ] No secret, live model benchmark or production service is involved.
- [ ] Receipt remains diagnostic telemetry, not a security attestation.

These are future acceptance requirements. No runtime experiment, test run or implementation was performed in Batch 356.

## 17. Open decisions

- Whether Option A TestProgram-compatible launcher is approved for a later isolated probe.
- Whether the current CLI can be retained exactly through a TestProgram subclass without changing module import state materially.
- Whether audit hook caller capture should be enabled in the first experiment or deferred to a second controlled run.
- Whether Q3 workflow binding is available with current read-only CI permissions.
- Whether a runtime probe should be run only on main, or on both main and PR branches with untrusted-workflow isolation.
- How to compare baseline CLI results without treating console parsing as authoritative.

## 18. Next batch

**Batch 357 — PR0 Runtime Probe Harness Bootstrap, Audit-Hook Self-Import Control and Non-Invasive Receipt Capture.**

- Finalize the minimal bootstrap import set and define telemetry self-import attribution.
- Determine whether the standard unittest TestProgram can be wrapped without changing discovery semantics.
- Define safe result-hook integration and module/path snapshot capture points.
- Specify the exact no-network/no-secret subprocess command contract and parent output channel.
- Documentation-only; no runtime probe, tests, parser, workflow, source or dependency changes.
