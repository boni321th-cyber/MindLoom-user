# PR0 Runtime Test Result Schema, Flaky-Test Triage and Failure Attribution Protocol — Batch 374

**Document ID:** MINDLOOM-ARCH-379  
**Research batch:** 374  
**Status:** IN_RESEARCH / DRAFT — result/triage contract; no test execution or code changes  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 370–378

---

## 1. Executive result

The test runner must emit a structured result for every discovered TestCase ID and every subtest failure. It must distinguish a real test regression from infrastructure, environment, policy and evidence-integrity failures.

A later passing rerun must never rewrite an earlier failed run as passing. Flakiness is a diagnosis across independent runs with identical source/runtime/policy identity, not a retry strategy.

The result collector should extend the Python 3.12 unittest TestResult lifecycle:
- startTest / stopTest;
- addSuccess / addFailure / addError;
- addSkip;
- addExpectedFailure / addUnexpectedSuccess;
- addSubTest;
- addDuration (available in Python 3.12).

Python 3.12 documents that addDuration reports elapsed time including cleanup functions, and that addSubTest reports each subtest result. The runner should preserve both the parent TestCase ID and subtest identity. [Python 3.12 unittest TestResult](https://docs.python.org/3.12/library/unittest.html)

Current suite status remains **NO_GO / NOT_RUN**. This is a result design only.

## 2. Result identity and schema

Every test result is bound to:
- source commit/tree/manifest digest;
- runtime image/Python/dependency lock;
- host and OCI policy digests;
- test discovery manifest and flattened TestCase ID;
- run ID and execution nonce;
- result schema version.

A result from another source, environment or policy cannot be merged into this run.

### 2.1 Per-test result fields

| Field | Meaning |
|---|---|
| schema_version | Test-result schema |
| run_id | Unique attempt |
| request_key | Deterministic input identity |
| test_id | Stable unittest ID: module.class.method |
| test_id_digest | Hash of normalized test ID |
| module_path | Relative source path |
| module_blob_sha | Pinned Git blob ID |
| class_name | TestCase class |
| method_name | Test method |
| subtest_id | Optional normalized subTest identity |
| discovery_index | Position in flattened suite |
| start_monotonic_ns | Parent/child monotonic start |
| duration_ns | Per-test duration |
| outcome | PASS/FAIL/ERROR/SKIP/etc. |
| exception_type | Safe exception class |
| failure_fingerprint | Normalized deterministic failure digest |
| source_frames | Bounded relative source frames and line numbers |
| skip_reason_code | Allowlisted skip classification |
| expected_skip | Whether profile explicitly permits it |
| fixture_events | Setup/cleanup outcome references |
| state_snapshot_ref | Before/after state snapshot |
| telemetry_event_range | Event sequence range for this test |
| resource_summary_ref | Optional resource delta |
| output_digest | Redacted stdout/stderr digest |
| attempt_number | Diagnostic attempt index; not an automatic retry |
| redaction_flags | Fields removed/truncated |

Do not include raw secrets, environment values, HTTP bodies, audio bytes, learner data, complete temp absolute paths or unbounded exception payloads.

### 2.2 Suite result fields

- expected/discovered/executed TestCase counts;
- test ID manifest digest;
- generated regression method count and ID digest;
- PASS/FAIL/ERROR/SKIP_EXPECTED/SKIP_UNEXPECTED/TIMEOUT/CANCELLED/NOT_RUN/INFRA_ERROR counts;
- subtest pass/failure counts;
- import errors and discovery failures;
- policy findings;
- event loss/overflow status;
- cleanup and residual-process status;
- final run status and parent receipt digest.

## 3. TestResult lifecycle mapping

| unittest callback | PR0 event | Required record |
|---|---|---|
| startTestRun | SUITE_STARTED | suite identity and discovery manifest |
| startTest(test) | TEST_STARTED | test ID, module hash, discovery index |
| addSuccess(test) | TEST_PASSED | duration and fixture cleanup result |
| addFailure(test, err) | TEST_FAILED | assertion fingerprint and bounded traceback |
| addError(test, err) | TEST_ERROR | exception type and source frames |
| addSkip(test, reason) | TEST_SKIPPED | reason code and allowlist match |
| addExpectedFailure(test, err) | TEST_EXPECTED_FAILURE | profile declaration and failure fingerprint |
| addUnexpectedSuccess(test) | TEST_UNEXPECTED_SUCCESS | required failure expectation violated |
| addSubTest(test, subtest, outcome) | SUBTEST_RESULT | parent test ID, bounded params and result |
| addDuration(test, elapsed) | TEST_DURATION | elapsed duration including cleanup |
| stopTest(test) | TEST_FINISHED | terminal outcome and state snapshot |
| stopTestRun | SUITE_FINISHED | counts, event integrity and cleanup summary |

The exact callback behavior must be verified against the pinned CPython 3.12.16 build. The runner should subclass TestResult rather than scrape human-readable unittest console output.

## 4. Outcome taxonomy

Each TestCase ID receives exactly one primary terminal outcome:

| Outcome | Meaning | Suite effect |
|---|---|---|
| PASS | Test and cleanup completed successfully | Pass |
| FAIL | Assertion failure | FAIL_TEST |
| ERROR | Unexpected exception in import/setup/test/teardown/cleanup | FAIL_TEST |
| SKIP_EXPECTED | Skip matches an explicitly approved profile rule | Allowed only under exact allowlist |
| SKIP_UNEXPECTED | Required test skipped or skip reason not approved | FAIL_TEST / FAIL_ENVIRONMENT |
| EXPECTED_FAILURE | Test explicitly declared expected failure and failed as expected | Not allowed by default; requires reviewed profile |
| UNEXPECTED_SUCCESS | Test marked expected failure but passed | FAIL_TEST |
| TIMEOUT | Parent deadline terminated the test/suite | TIMEOUT |
| CANCELLED | Owner/workflow cancellation | CANCELLED |
| NOT_RUN | Discovered but not executed due earlier stop | INCOMPLETE |
| INFRA_ERROR | Host/runtime/result collector prevented reliable execution | INCOMPLETE |

The pinned suite has no expectedFailure decorators in the reviewed test source. The universal-ingestion symlink test calls skipTest when symlink creation fails; on the approved Linux tmpfs profile this should be treated as SKIP_UNEXPECTED unless the host preflight explicitly proves symlinks are unsupported.

### 4.1 Setup/teardown precedence

- setUp exception: ERROR; tearDown is not assumed to run.
- skipTest in setUp: SKIP; tearDown is not assumed to run.
- test method assertion: FAIL.
- test method unexpected exception: ERROR.
- tearDown exception after a successful test: ERROR.
- addCleanup exception: ERROR.
- subTest failure: parent test has a failure outcome even if later subtests continue.
- timeout/cancel before test completion: TIMEOUT/CANCELLED, not PASS.
- cleanup failure can never be hidden by a successful test method.

This is why fixture cleanup should be registered with addCleanup immediately after allocating a resource.

## 5. Failure precedence

The final run status is determined by the highest-severity evidence/policy condition, not by unittest's exit code alone.

Order of precedence:
1. **FAIL_INTEGRITY** — source/report/event digest mismatch, event gap, tampered receipt.
2. **FAIL_POLICY** — forbidden network/write/process/credential access succeeds.
3. **INCOMPLETE / INFRA_ERROR** — missing required telemetry, host/runtime failure, collector crash or unknown child state.
4. **TIMEOUT / OOM / CANCELLED** — runtime termination state.
5. **FAIL_ENVIRONMENT** — required dependency/configuration missing or inconsistent.
6. **FAIL_TEST** — assertion failure or unexpected exception with complete evidence.
7. **PASS** — every required test passes, expected skips only, all policy/telemetry/cleanup gates pass.

A test suite with zero failures but incomplete telemetry is not PASS. A test suite with a forbidden external connection is FAIL_POLICY even if all assertions pass.

## 6. Failure fingerprint

A stable failure fingerprint is calculated from:
- TestCase ID;
- outcome category;
- exception class;
- normalized assertion site/source frames;
- normalized message after redaction;
- source blob SHA;
- dependency/image identity.

Exclude:
- run ID;
- timestamp;
- PID/TID/container ID;
- temp absolute path;
- memory address;
- event sequence number;
- randomized object repr.

Do not call arbitrary repr() on exception objects or subTest params. Use a bounded, type-aware serializer and redact before hashing.

## 7. Failure attribution matrix

| Category | Evidence | Attribution |
|---|---|---|
| TEST_REGRESSION | Same deterministic test ID fails under identical input/policy | Product/test logic regression |
| ORDER_DEPENDENT | Outcome changes by module/method order | Shared state/fixture leak |
| TIME_FLAKY | Same identity, mixed outcomes correlate with wall-clock/timing | Clock/timing sensitivity |
| RESOURCE_FLAKY | Failure correlates with CPU/RSS/PID/disk limits | Resource budget or unbounded work |
| DEPENDENCY_DRIFT | Package/module origin/version differs | Environment/image mismatch |
| HOST_INFRA | OCI/cgroup/seccomp/telemetry unavailable | Host/runtime issue |
| NETWORK_POLICY | Socket/DNS attempt or external connect success | Test mock gap or policy violation |
| FILESYSTEM_POLICY | Write outside TMPDIR or source mutation | Fixture/sandbox violation |
| CREDENTIAL_POLICY | Secret variable/file visible or accessed | Parent/child separation failure |
| FIXTURE_LEAK | Environment/sys.modules/path/cache/DB/thread state remains | Test isolation defect |
| DISCOVERY_ERROR | Missing module, duplicate ID, import error | Test discovery/source closure issue |
| RESULT_COLLECTOR | TestResult callback missing, event gap, output cap | Instrumentation/reporting issue |
| EXPECTED_SKIP | Profile-approved skip with exact reason | Allowed but reported |
| UNEXPECTED_SKIP | Missing package/host capability hides required coverage | Environment or test coverage failure |

Attribution can be provisional. The report must preserve the raw failure category even if a later investigation changes the suspected root cause.

## 8. Flaky-test detection and triage

### 8.1 Definition

A test is a flakiness candidate only when:
- the same test ID is executed in independent fresh processes;
- source, image, dependency lock, test selection and policy digests match;
- one run passes and another fails/errors/skips unexpectedly;
- no source/dependency/host/policy change explains the difference.

A single failure is a failure, not a flake. A later pass does not erase it.

### 8.2 Triage sequence

1. Preserve the original failing run and artifact.
2. Check source/tree/manifest identity.
3. Check image/Python/dependency lock.
4. Check host preflight and cgroup/OOM/timeout evidence.
5. Check network/filesystem/process policy events.
6. Check test order and state snapshots.
7. Check environment/sys.modules/cache/DB/audio fixture state.
8. Check clock/timing and TestClient thread behavior.
9. If authorized, run a separate diagnostic attempt with a new run ID and fresh temp state, preserving all original digests.
10. Compare outcomes by TestCase ID and failure fingerprint.

A mixed outcome across identical runs creates a FLAKY_CANDIDATE. Confirmation requires repeated independent evidence; do not infer a flake from a single pass after a failure.

### 8.3 Retry policy

- No automatic retry inside the same run ID.
- No automatic rerun to convert a failed CI job into a green job.
- A diagnostic rerun requires a new run ID and new TMPDIR/RAG DB/audio cache.
- A rerun that changes source, image, dependencies, host or policy is a different input and cannot establish flakiness of the original run.
- The first failed result remains immutable.
- Retry count and reason are recorded.
- Owner approval is required before repeated diagnostic runs if they consume meaningful runner/provider resources.

### 8.4 Quarantine policy

A required test may not be silently quarantined or excluded to make the suite pass.

If a test is quarantined:
- record its exact test ID and reason;
- mark it QUARANTINED_FAIL / NOT_ACCEPTED;
- retain its failure history;
- keep final suite status non-PASS while a required test is quarantined;
- require a separate approved test-plan change to redefine whether the test is required.

Quarantine is a visibility mechanism, not a pass state.

## 9. Skip and expected-failure policy

- Every expected skip must be tied to an exact test ID, profile and reason code.
- No broad "optional dependency unavailable" skip is allowed when the profile requires that dependency.
- The default suite's chemistry tests explicitly assert unavailable behavior for absent optional packages; they do not silently skip.
- The symlink test should run on the approved Linux profile; a skip indicates host capability failure.
- Expected-failure decorators require explicit review; no such decorator was observed in the pinned test source.
- UnexpectedSuccess is a failure because the declared expected failure no longer matches behavior.

Python unittest supports skip decorators, skipTest and expectedFailure; its TestResult separately records skips, expected failures and unexpected successes. The PR0 runner must preserve these distinctions. [Python 3.12 unittest](https://docs.python.org/3.12/library/unittest.html)

## 10. Failure report privacy

The parent report may include:
- test ID and source blob;
- exception class;
- relative source frames and line numbers;
- normalized assertion fingerprint;
- bounded redacted message;
- resource/telemetry references;
- skip reason code.

It must not include:
- raw tokens/headers;
- environment values;
- private file contents;
- full HTTP request/response bodies;
- audio payloads;
- real learner records;
- unredacted temp/host absolute paths;
- arbitrary object repr() output.

The detailed raw traceback may remain in a restricted ephemeral parent log if retention policy permits; the published artifact uses a redacted summary.

## 11. Result and triage finding codes

- RES001 — test result lacks stable TestCase ID.
- RES002 — discovered test has no terminal outcome.
- RES003 — multiple primary outcomes assigned to one test ID.
- RES004 — subTest failure omitted from parent outcome.
- RES005 — setup/teardown/cleanup error misclassified as pass.
- RES006 — skip reason not allowlisted.
- RES007 — expected failure accepted without profile declaration.
- RES008 — unexpected success ignored.
- RES009 — exception fingerprint contains run-specific noise.
- RES010 — failure output contains secret/learner data.
- FLK001 — same test ID has mixed outcomes across identical inputs.
- FLK002 — rerun changed source/environment/policy but was labeled same-input.
- FLK003 — failed run overwritten by later passing rerun.
- FLK004 — required test quarantined and suite reported PASS.
- FLK005 — repeated retry performed without authorization.
- FLK006 — flaky classification based on one pass/fail pair without adequate evidence.
- FLK007 — infrastructure failure misclassified as test flake.

## 12. Acceptance gates

- [ ] Result collector extends Python 3.12 TestResult callbacks.
- [ ] Every discovered test ID receives exactly one primary terminal outcome.
- [ ] SubTest failures are represented and linked to the parent test.
- [ ] Setup/teardown/addCleanup errors are not hidden.
- [ ] Expected and unexpected skips are distinguished.
- [ ] Failure precedence matches policy/integrity/infra/test hierarchy.
- [ ] Failure fingerprints exclude run-specific noise and redact sensitive fields.
- [ ] Original failed run remains immutable after diagnostic rerun.
- [ ] Reruns use new run ID and fresh temporary state.
- [ ] Quarantine cannot convert a required failure into PASS.
- [ ] Test output and tracebacks are bounded and redacted.
- [ ] No tests, source, runtime or workflow changes in this batch.

## 13. Next batch

**Batch 375 — PR0 Final Evidence Report, Consolidated Go/No-Go Gate and Research-to-Implementation Handoff.**

- Consolidate all PR0 architecture documents and unresolved evidence into a single release checklist.
- Define the minimum evidence package required before implementation approval.
- Separate documentation completion, implementation approval, runtime execution authorization and production deployment approval.
- Provide a strict handoff plan that begins with research review, not code edits.
- Documentation-only; no implementation or test execution.
