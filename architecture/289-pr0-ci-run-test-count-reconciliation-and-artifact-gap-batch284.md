# PR0 CI Run Evidence Reconciliation, Test Count Discrepancy and Artifact Gap — Batch 284

**Document ID:** MINDLOOM-ARCH-289  
**Research batch:** 284  
**Status:** HISTORICAL CI EVIDENCE RECONCILED; ARTIFACT GAP REMAINS  
**Repository:** boni321th-cyber/MindLoom-user  
**Workflow:** MindLoom core tests (ID 449945844)  
**Run:** 51945077672  
**Source commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Unit-test job:** 160604096997

---

## 1. Executive result

The earlier 655-vs-654 discrepancy is resolved.

The unit-test log reports:
- command: python -m unittest discover -s tests -v;
- summary: Ran 655 tests in 4.314s;
- final result: OK;
- 654 test cases appear as complete single-line verbose records;
- one additional test record is split across two log lines because an ONNX Runtime warning was written into the same output line before unittest printed its final "ok".

The split test is:
- test_audio_and_word_metadata_are_cached_together
- test_voice_alignment.VoiceAlignmentTests.test_audio_and_word_metadata_are_cached_together
- first log line contains the test name and ONNX Runtime warning;
- the immediately following log line contains "ok".

After reconstructing that split record:
- total test cases = 655;
- fully qualified unique test identities = 655;
- duplicate fully qualified test identities = 0;
- failed/error test lines = 0;
- skipped test lines = 0;
- summary = OK.

The prior count of 654 was a log-line parsing limitation, not a missing test result.

However, the workflow run has **no uploaded artifacts**. The successful test result is supported by the retained job log only; it does not include a machine-readable JUnit/JSON result bundle, CCM report, dependency receipt or reproducible artifact archive.

## 2. Exact run and job evidence

### Workflow run
| Field | Value |
|---|---|
| Workflow name | MindLoom core tests |
| Workflow ID | 449945844 |
| Run ID | 51945077672 |
| Event | push |
| Commit | 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 |
| Conclusion | success |
| Run date in log | 2026-12-26 UTC |

### Jobs
| Job | Conclusion | Status |
|---|---|---|
| migration-validation | success | completed |
| web-build | success | completed |
| unit-tests | success | completed |
| topic-benchmark | skipped | completed |

### Unit-test job
| Field | Value |
|---|---|
| Job ID | 160604096997 |
| Test command | python -m unittest discover -s tests -v |
| Python | CPython 3.12.16 |
| Runner image | ubuntu-26.04, release 20261214.36.1 |
| Git | 2.56.1 |
| Tests reported | 655 |
| Duration | 4.314 seconds |
| Final output | OK |

## 3. Exact reconciliation method

The log was re-fetched and parsed as raw text.

1. Counted complete verbose unittest records with fully qualified test identifiers and terminal status.
2. Found 654 records with a complete single-line status.
3. Found one additional test line where ONNX Runtime emitted a warning after the unittest separator and before the final status.
4. Verified the next line contains the standalone "ok" status.
5. Reconstructed that one record using its full test method/class identifier.
6. Recounted fully qualified test identities and checked duplicates.
7. Compared the reconstructed count with unittest's final summary.

Result:

| Metric | Count |
|---|---:|
| Complete single-line test records | 654 |
| Split test record | 1 |
| Reconstructed total | 655 |
| unittest summary | 655 |
| Unique fully qualified test identities | 655 |
| Duplicate fully qualified identities | 0 |
| Failed/error records | 0 |
| Skipped records | 0 |

The one split output record is not a failed test or a missing test. It is an interleaved logging event.

## 4. ONNX Runtime output interleaving

The affected test line includes an ONNX Runtime device-discovery warning about an unrecognized PCI bus identifier. The test's final status "ok" appears on the following line.

Consequences:
- naive one-line regex counting undercounts verbose unittest output;
- future CI evidence parsers must tolerate interleaved native-library stderr/stdout;
- a robust test-result artifact is preferable to parsing console logs;
- do not classify arbitrary lines containing "Skipping" as skipped tests; the ONNX message is not a unittest skip.

The warning is not evidence of a test failure. The test summary remains OK.

## 5. Artifact audit

The GitHub workflow-run artifact query returned an empty list.

No artifact was attached to run 51945077672:
- no JUnit XML;
- no JSON test result file;
- no dependency lock receipt;
- no source manifest;
- no CCM report;
- no proof graph;
- no SHA256SUMS bundle;
- no benchmark output artifact.

Therefore:
- the 655 test count can be verified from the log;
- the test suite result is historically PASS for the exact commit;
- the run is not a reproducible evidence bundle;
- no parser or independent-oracle correctness claim can be derived from this CI run.

## 6. Skipped benchmark interpretation

The topic-benchmark job was skipped.

This means:
- no topic-benchmark result was produced;
- skipped is not a pass for benchmark evidence;
- the workflow's overall success does not imply that topic benchmark ran;
- topic-benchmark should not be used as a required check until it runs deterministically and emits evidence.

GitHub status semantics can treat skipped jobs as successful for required checks. This reinforces Batch 282's requirement that the PR0 gate be non-skippable and explicitly verify its report status.

## 7. Additional log observations

- The job token permissions shown in the log were Actions: read, Contents: read and Metadata: read.
- The log reports a cache mode of write; this is cache behavior, not proof of GitHub token write permission.
- actions/checkout@v4 and actions/setup-python@v5 emitted a Node.js 20 deprecation warning and were forced to run on Node.js 24.
- Two AIEngine quota/fallback log messages appeared after the unittest summary. The log alone does not establish whether those messages came from live provider access or test-controlled behavior; no conclusion about external provider calls is made.
- No secrets or API key values were emitted in the inspected test log.

## 8. CI evidence status

| Evidence claim | Result |
|---|---|
| Exact commit identified | PASS |
| Exact Python runtime identified | PASS |
| Exact test command identified | PASS |
| 655 tests reported | PASS |
| 655 unique fully qualified tests reconciled | PASS |
| Failures/errors in unit-test summary | none |
| Skipped unittest methods | none detected |
| topic-benchmark executed | NO — skipped |
| migration-validation job | PASS |
| web-build job | PASS |
| CCM artifact present | NO |
| JUnit/JSON test artifact present | NO |
| Dependency lock artifact present | NO |
| Independent oracle receipt | NO |
| Resource profile artifact | NO |
| Complete production readiness proof | NO |

## 9. Required future CI evidence improvement

For PR0 and future CI:
- generate a machine-readable test result artifact (JUnit XML or structured JSON) from the test runner;
- preserve test ID, class/module, status, duration and skip/failure reason;
- keep console logs as secondary diagnostics;
- upload one artifact archive with a SHA256SUMS file;
- parse summary counts from structured output, not console line count;
- record exact command, runtime, dependency lock digest and workflow run/attempt;
- report skipped benchmark jobs separately;
- keep CCM evidence separate from broad unit-test results.

No test was rerun in this batch. This is a read-only reanalysis of the existing GitHub Actions run.

## 10. Next batch

**Batch 285 — PR0 Machine-Readable Test Evidence Receipt and Test-Result Reconciliation Schema.**

- Define the JUnit/JSON evidence schema for test collection/execution/skip/failure counts.
- Specify how test IDs and duplicate parameterized cases are represented.
- Define console-log reconciliation as a secondary integrity check, not the primary count.
- Bind test result artifact digest to commit, workflow run, job, attempt, Python version and dependency lock.
- Documentation-only; no workflow, test, parser, dependency or source changes.
