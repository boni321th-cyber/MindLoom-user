# PR0 Machine-Readable Test Evidence Receipt and Test-Result Reconciliation Schema — Batch 285

**Document ID:** MINDLOOM-ARCH-290  
**Research batch:** 285  
**Status:** IN_RESEARCH / DRAFT — evidence schema and runner protocol; no workflow or test code changed  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 257, 282, 284 and 289

---

## 1. Executive result

The current MindLoom CI unit-test job uses CPython unittest discovery and reports 655 tests, but its run has no machine-readable result artifact.

Recommended direction:
- produce a strict JSON test-result document from unittest.TestResult hooks;
- keep the JSON as the canonical evidence format;
- optionally derive JUnit XML from that JSON for CI UI interoperability;
- distinguish discovered, started, body-executed, skipped, failed, errored, expected-failure and unexpected-success counts;
- record subtests separately because unittest does not count subtests as separate TestCase executions;
- hash stable test outcomes separately from volatile run metadata and durations;
- preserve console logs only as secondary evidence.

No third-party test-result package is required. Python 3.12.16 standard-library unittest exposes TestResult hooks, loader errors and per-test duration support.

## 2. Why JSON is canonical and JUnit is derivative

JUnit XML is widely consumed by CI tools, but implementations differ in how they encode:
- skipped tests;
- expected failures;
- test suites/classes;
- parameterized cases;
- nested subtests;
- collection errors;
- time values;
- duplicate test names.

A custom strict JSON schema can represent unittest's actual lifecycle without losing distinctions. JUnit XML may be generated from the JSON for display, but it must not become the canonical evidence source.

Recommended artifacts:
- unit-test-results.json — canonical structured result;
- unit-test-execution-receipt.json — run/toolchain identity and duration;
- junit.xml — optional derived presentation;
- SHA256SUMS — member integrity.

The CCM parser test suite and the broad MindLoom application unit-test suite must remain separate evidence sets. A passing application test suite does not prove that the static parser is correct; a passing parser suite does not prove learner-facing application behavior.

## 3. unittest lifecycle hooks

Python 3.12.16 unittest provides:
- TestLoader.discover and TestSuite.countTestCases for collection;
- TestLoader.errors for non-fatal load/discovery errors;
- TestResult.testsRun for started test cases;
- startTest/stopTest;
- addSuccess;
- addFailure;
- addError;
- addSkip;
- addExpectedFailure;
- addUnexpectedSuccess;
- addSubTest;
- addDuration (available since Python 3.12).

A custom result class can record outcomes without changing test method bodies. It must call the parent implementation where needed so TextTestRunner semantics remain intact.

### 3.1 Collection
- Run the same discovery command and start directory as the existing workflow.
- Capture the TestSuite count before execution.
- Capture TestLoader.errors.
- Record synthetic _FailedTest cases created for import/load errors.
- Do not silently discard load errors.
- Preserve the exact discovery pattern and top-level directory.

### 3.2 Execution
- Record each test's fully qualified ID from TestCase.id().
- Capture start and stop events.
- Record final status exactly once per test case.
- Capture addSubTest events as child records, not additional top-level tests.
- Capture expected failures and unexpected successes distinctly.
- Capture duration via addDuration or monotonic start/stop timing.
- Do not change test ordering, fixtures, setUp/tearDown, cleanup or exception behavior.

## 4. Test identity and duplicate policy

### 4.1 Canonical test ID

Use the fully qualified unittest ID:
- module;
- class qualified name;
- test method name.

For generated test methods, use the actual generated method ID returned by TestCase.id(), not a guessed template name.

### 4.2 Duplicate identities

- Two tests with the same method name in different classes are distinct because the full ID differs.
- The same full test ID appearing twice in one discovered suite is a duplicate execution unless an explicit suite policy allows it.
- Duplicate full IDs must be reported, not silently deduplicated.
- Parameterized cases created as unittest subtests remain one top-level test ID with separate subtest records.
- If a test framework creates distinct TestCase objects with parameter suffixes in id(), those IDs remain distinct.

### 4.3 Subtest identity

For each subtest:
- parent test ID;
- deterministic subtest sequence number;
- optional bounded message;
- parameter digest;
- outcome status;
- exception type/failure digest if failed.

Do not serialize arbitrary subtest parameter objects directly. Use a bounded safe projection; unsupported objects are represented by type and a stable digest of a sanitized representation, or omitted with an explicit status.

## 5. Result status taxonomy

Each top-level test case has exactly one status:

| Status | Meaning |
|---|---|
| PASSED | addSuccess |
| FAILED | assertion failure |
| ERRORED | unexpected exception |
| SKIPPED | addSkip |
| EXPECTED_FAILURE | expectedFailure decorator and failure/error |
| UNEXPECTED_SUCCESS | expectedFailure decorator but test passes |
| INTERRUPTED | process stopped before a final outcome |
| COLLECTION_ERROR | synthetic load/import test failed before ordinary test execution |

Subtests have their own PASS/FAIL/ERROR status and do not increase top-level testsRun.

### 5.1 CI acceptance policy

For a required PR0 parser test suite:
- FAILED = blocking;
- ERRORED = blocking;
- UNEXPECTED_SUCCESS = blocking;
- COLLECTION_ERROR = blocking;
- INTERRUPTED = blocking;
- SKIPPED = allowed only by an explicit test-ID/reason/expiry allowlist; default is zero skips;
- EXPECTED_FAILURE = allowed only by an explicit test-ID/issue/expiry allowlist; default is zero expected failures;
- PASSED = accepted.

For the broader application unit-test suite, any intentional skips or expected failures must be reported separately and never counted as passes.

## 6. Count semantics and invariants

Required counters:

| Counter | Definition |
|---|---|
| discovered_count | Test cases in the loaded TestSuite before execution |
| tests_run | TestResult.testsRun / started test cases |
| body_executed_count | tests_run minus skipped-before-body cases |
| passed_count | Top-level PASSED |
| failed_count | Top-level FAILED |
| error_count | Top-level ERRORED |
| skipped_count | Top-level SKIPPED |
| expected_failure_count | Top-level EXPECTED_FAILURE |
| unexpected_success_count | Top-level UNEXPECTED_SUCCESS |
| interrupted_count | Top-level INTERRUPTED |
| collection_error_count | Top-level COLLECTION_ERROR |
| subtest_count | Total child subtest records |
| subtest_failed_count | Failed child subtests |
| duplicate_test_id_count | Duplicate fully qualified top-level IDs |

Required reconciliation:
- discovered_count equals the sum of final top-level status counts;
- tests_run equals the number of started top-level test cases;
- for a completed run, tests_run equals discovered_count unless the runner explicitly records an interrupted/unstarted remainder;
- body_executed_count equals tests_run minus cases skipped before body execution;
- subtest_count is never added to tests_run;
- duplicate IDs are never silently collapsed;
- a successful CI gate requires failed/error/unexpected-success/collection-error/interrupted counts to be zero.

Do not sum the unittest failures list directly to obtain test case count: subtest failures can appear in failure collections without representing additional top-level test cases.

## 7. Proposed JSON schema structure

The canonical JSON document uses JSON Schema Draft 2020-12 and strict objects.

### Top-level fields

- schema_id;
- schema_version;
- evidence_kind = unittest_result;
- repository;
- source_commit;
- test_source_set_digest;
- discovery;
- execution;
- results;
- subtests;
- summary;
- integrity.

### Discovery object
- command;
- start_directory;
- filename_pattern;
- loader_class;
- suite_count;
- loader_errors;
- collection_error_test_ids.

### Execution object
- python_implementation;
- python_version_full;
- platform;
- workflow_id;
- run_id;
- run_attempt;
- job_id;
- job_name;
- event;
- commit_sha;
- dependency_lock_digest;
- runner_image_release;
- start/end timestamps;
- total duration.

### Test result object
- test_id;
- occurrence_index;
- status;
- duration_ns (volatile; excluded from stable result digest);
- failure_type;
- failure_message_digest;
- traceback_digest;
- skip_reason;
- expected_failure marker;
- source test file where known.

### Subtest object
- parent_test_id;
- sequence;
- parameter_digest;
- bounded label;
- status;
- failure_type;
- traceback_digest.

### Summary object
All counters from Section 6.

### Integrity object
- digest_algorithm;
- digest_domain;
- canonicalization_library/version;
- stable_result_digest;
- execution_receipt_digest;
- console_log_digest;
- optional JUnit digest.

## 8. Stable result digest vs execution receipt

### 8.1 Stable test-result projection

Include:
- source commit;
- test-source-set digest;
- discovery command/pattern;
- sorted test IDs and final statuses;
- subtest identities/statuses;
- stable failure/skip classification codes;
- count summary.

Exclude:
- start/end timestamps;
- per-test durations;
- runner hostname;
- absolute workspace path;
- workflow run ID;
- artifact URL;
- raw traceback text;
- console interleaving.

Digest:

[
D_{tests} = SHA256(
	exttt{"MINDLOOM-UNIT-TEST-RESULTS-v1\0"} ; || ; JCS(stable_test_projection)
)
]

### 8.2 Execution receipt

Include:
- run/workflow/job identity;
- exact Python and OS image versions;
- Git version;
- dependency lock digest;
- action SHAs;
- start/end/duration;
- actual command and environment policy;
- test-result digest;
- console log digest;
- JUnit digest if produced.

Digest:

[
D_{test_receipt} = SHA256(
	exttt{"MINDLOOM-UNIT-TEST-RECEIPT-v1\0"} ; || ; JCS(execution_receipt)
)
]

The result digest is stable for identical test outcomes and source/tooling projection. The execution receipt changes between CI runs.

## 9. Console-log reconciliation

Console logs are secondary evidence.

The log parser should:
- identify test records by fully qualified ID and terminal status;
- support multi-line/interleaved stdout/stderr;
- recognize that a test status may appear on the following line;
- distinguish native-library warnings from unittest skip output;
- count only terminal result records;
- reconcile log-derived counts with JSON TestResult counters;
- report ambiguous/unparsed records rather than guessing;
- never use line count as the primary test count.

The Batch 284 historical case is the required regression fixture:
- 655 tests reported by unittest;
- 654 complete one-line records;
- one test line interrupted by ONNX Runtime warning;
- standalone "ok" on the following line;
- reconstructed total 655;
- 655 unique fully qualified test IDs.

The future test-result artifact should eliminate the need for this reconstruction.

## 10. Historical run 51945077672 evidence mapping

Reconstructed from logs only:

| Field | Value |
|---|---|
| command | python -m unittest discover -s tests -v |
| tests_run | 655 |
| passed | 655 |
| failed | 0 |
| errors | 0 |
| skipped | 0 |
| expected failures | 0 observed |
| unexpected successes | 0 observed |
| split console records | 1 |
| unique fully qualified IDs | 655 |
| runtime | CPython 3.12.16 |
| duration | 4.314 seconds |
| artifact | absent |

Mark this evidence with source=console_log_reconstruction and machine_receipt_present=false. Do not retroactively claim that a structured result file existed.

## 11. Application CI vs PR0 parser CI

Keep these result domains separate:

### Application unit tests
- run existing application test suite;
- may import MindLoom modules;
- test learner-facing/backend/frontend contracts;
- evidence comes from unit-tests job.

### PR0 parser conformance tests
- test static parser grammar, source mapping, binding, candidate completeness, report schema and JCS;
- must not import or execute application modules;
- use parser fixture source strings and pinned source blobs;
- separate job and separate test-result receipt.

### CCM source inventory
- static source evidence only;
- not a test suite;
- must not be labelled as tests passed.

Do not combine these counts into a single "all tests" metric.

## 12. Artifact and failure behavior

- JSON result schema failure → CI evidence FAILED.
- discovered_count/tests_run mismatch → FAILED unless explicitly interrupted.
- duplicate test ID → FAILED by default.
- malformed result output → FAILED.
- missing result artifact → FAILED for a required evidence job.
- JUnit XML mismatch with canonical JSON → JUnit discarded; JSON remains authoritative only if independently valid.
- console log count mismatch → diagnostic warning/failure according to configured strictness; never overwrite structured result.
- no artifact upload → job cannot be marked evidence-complete.

## 13. Acceptance criteria

- [ ] JSON schema Draft 2020-12 with strict objects.
- [ ] Test IDs are fully qualified and unique.
- [ ] Collection and execution counts are separate.
- [ ] Skips and expected failures are explicit.
- [ ] Unexpected success is explicit and blocking.
- [ ] Subtests are separate from top-level test counts.
- [ ] Loader/discovery errors are recorded.
- [ ] Durations/timestamps are excluded from stable result digest.
- [ ] Execution receipt binds exact workflow/job/commit/runtime/dependency lock.
- [ ] Console log parser handles interleaved warning output.
- [ ] Historical 655/654 case reconstructs to 655.
- [ ] No JUnit dependency is added to production requirements.
- [ ] Application and PR0 parser test evidence remain separate.

## 14. References

- Python 3.12.16 unittest documentation: https://docs.python.org/3.12/library/unittest.html
- TestLoader discovery and loader errors: https://docs.python.org/3.12/library/unittest.html#test-discovery
- TestResult callbacks, subtests and duration support: https://docs.python.org/3.12/library/unittest.html#unittest.TestResult

## 15. Next batch

**Batch 286 — PR0 Historical CI Evidence Bundle Reconstruction and Provenance Completeness Matrix.**

- Define which historical facts can be reconstructed from the existing log and which are permanently absent.
- Create a completeness matrix for source SHA, workflow, job, runtime, dependencies, actions, test outcomes, artifacts and benchmark status.
- Specify a historical receipt format that clearly labels reconstructed vs natively emitted fields.
- Avoid inventing missing artifacts or claiming retroactive reproducibility.
- Documentation-only; no workflow, test, parser, dependency or source changes.
