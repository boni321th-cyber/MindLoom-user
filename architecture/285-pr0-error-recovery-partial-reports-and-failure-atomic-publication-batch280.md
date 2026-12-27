# PR0 Error Recovery, Partial Reports and Failure-Atomic Artifact Publication — Batch 280

**Document ID:** MINDLOOM-ARCH-285  
**Research batch:** 280  
**Status:** IN_RESEARCH / DRAFT — recovery/publication protocol; no implementation or workflow changes  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 266, 269, 271 and 284

---

## 1. Executive result

PR0 must distinguish recoverable source-level incompleteness from failures that invalidate the report process itself.

- A required source file with unsupported syntax or a syntax error may produce a PARTIAL diagnostic report if the exact source bytes/hash are valid and the parser process remained trustworthy.
- A parser crash, timeout, memory-limit breach, import/side-effect violation, source hash mismatch, report schema failure or digest mismatch produces FAILED.
- A PARTIAL or FAILED report must never be uploaded under the name or status of a publishable complete CCM.
- A COMPLETE report is published only after all source, parser, schema, semantic, JCS and artifact checks pass.
- Artifact publication must be failure-atomic: the CI job cannot leave an old/stale report appearing to belong to a new run.

The parent process should isolate per-file parsing, continue after recoverable file-level errors to collect diagnostics, and stop immediately on source/config integrity or process-safety failures.

## 2. Failure classes

### 2.1 Fatal — report FAILED

| Class | Examples | Response |
|---|---|---|
| Source integrity | commit/tree/blob mismatch, required path missing, invalid Git mode | Stop source parsing; report FAILED |
| Parser process safety | worker crash, timeout, memory breach, forbidden import/side effect | Terminate affected worker/run; FAILED |
| Toolchain/config integrity | wrong Python version, config digest mismatch, unpinned JCS/validator | Stop; FAILED |
| Protocol integrity | malformed worker response, oversized output, invalid IPC envelope | Stop; FAILED |
| Report contract | JSON Schema failure, duplicate record IDs, invalid status derivation | FAILED |
| Canonical integrity | JCS failure or report digest mismatch | FAILED |
| Publication integrity | final artifact bundle incomplete, hash mismatch or upload failure | job FAILED; no publishable artifact |

### 2.2 Recoverable — report PARTIAL

| Class | Examples | Response |
|---|---|---|
| Required file syntax | SyntaxError in a hash-verified required source file | Mark file parse error; continue other files; PARTIAL |
| Unsupported grammar | Dynamic declaration, unknown decorator, unrecognized tuple/loop pattern | Preserve candidate/unresolved; PARTIAL |
| Required record unresolved | Missing handler symbol, ambiguous alias, subject mapping unresolved | PARTIAL |
| Cross-file mismatch | Router/validator/test parity differs from baseline | PARTIAL |
| Configured limit reached | File exceeds approved byte/node/depth/record ceiling without worker crash | Mark not evaluated; PARTIAL |
| Optional source unavailable | Optional file absent or unreadable | Warning; may remain COMPLETE if no required invariant depends on it |

### 2.3 Informational/warning — may remain COMPLETE

- Optional runtime manifest comparison not run.
- Oracle correctness outside PR0 scope.
- Resource profile not measured.
- Benchmark job skipped.
- Optional non-required source unavailable.
- Human-readable excerpt omitted.

Warnings must never conceal a required source/parser failure.

## 3. Per-file worker isolation

### 3.1 Parent/worker boundary

Recommended execution model:
- Parent process verifies commit/tree/blob manifest.
- Parent reads exact raw blob bytes by object ID.
- Parent starts one isolated parser worker per source file or bounded file batch.
- Worker receives only source bytes, path identity, parser config and extractor IDs.
- Worker has no application import path, secrets, provider variables, network access or database configuration.
- Worker returns a bounded structured result through stdout/IPC.
- Parent validates worker envelope and merges only verified outputs into the proof graph.

The worker must never receive a filesystem path that it can use to read arbitrary repository files. Source bytes are passed as data.

### 3.2 Worker resource boundary

- Hard wall-clock timeout.
- OS/container-enforced memory ceiling where available.
- Bounded stdout/stderr.
- Bounded process count.
- Sanitized environment.
- Temporary working directory.
- No network egress.
- No inherited Git credentials, provider secrets or deployment variables.
- No shared mutable output directory between workers.

If memory isolation is unavailable, record MEMORY_LIMIT_UNENFORCED and do not claim full process containment. A configured Python timeout is not a memory sandbox.

### 3.3 Worker result envelope

Required fields:
- protocol_version;
- source path and raw SHA-256;
- parser runtime/config digest;
- worker status;
- parsed node count;
- candidate records;
- unresolved candidates;
- findings;
- source spans;
- stdout/stderr digests and bounded diagnostics;
- elapsed time;
- enforced/unenforced resource limits.

The parent rejects a worker response if its path/hash/config does not match the request.

## 4. Recovery behavior

### 4.1 Required file parse error
- Keep the exact file hash and bytes in the source manifest.
- Emit PAR010 with syntax location if available.
- Mark that file's AST/scope/candidate/extractor checks NOT_EVALUATED.
- Continue parsing other required files to collect independent diagnostics.
- Do not emit zero declarations for the failed file.
- Set report status PARTIAL unless another fatal error exists.

### 4.2 Unsupported candidate
- Preserve candidate ID and source span.
- Record the unsupported AST pattern and extractor.
- Mark required dependent records unresolved.
- Continue other independent extractors.
- Set PARTIAL if the candidate affects a required invariant.

### 4.3 Worker timeout/crash
- Terminate worker and collect bounded diagnostics.
- Mark PAR001 fatal.
- Stop the run if worker safety is compromised; do not continue launching workers after a memory/system integrity breach.
- A deterministic parser timeout is not retried automatically.

### 4.4 Worker protocol error
- Reject malformed JSON, wrong path/hash, duplicate candidate IDs, unknown protocol version or output exceeding limits.
- Mark PAR012/ENV001 fatal as appropriate.
- Do not merge any output from that worker.

### 4.5 Cross-file dependency failure
- Preserve upstream record status.
- Mark dependent graph nodes NOT_EVALUATED.
- Do not create fabricated relationship targets.
- Continue independent source groups only if the parent and graph remain trustworthy.

## 5. Report status and CI job conclusion

| Report status | Diagnostic artifact | Publishable CCM | CI job conclusion |
|---|---|---|---|
| COMPLETE | yes | yes, after digest verification | success |
| PARTIAL | yes, explicitly non-publishable | no | failure/blocking |
| FAILED | diagnostics only if safely constructible | no | failure/blocking |
| CANCELLED/INTERRUPTED | interruption marker/log only | no | cancelled/failure |

The CI job must not return exit code 0 for PARTIAL or FAILED. A human-readable diagnostic artifact does not turn a blocking report into a passing build.

## 6. Artifact set

### 6.1 Complete run bundle

One archive containing:
- ccm-report.json;
- ccm-execution-receipt.json;
- source-manifest.json;
- proof-graph.json or bounded proof-graph summary;
- parser-summary.json;
- schema-validation.json;
- jcs-conformance-summary.json;
- test-results.json;
- SHA256SUMS;
- README.txt describing report status and scope.

The report and receipt are separately digested under their domain prefixes.

### 6.2 Partial run bundle

One archive containing:
- partial diagnostic report with report_status=PARTIAL;
- source manifest and source hashes;
- parser/candidate summary;
- unresolved candidate ledger;
- findings;
- non-publishable marker;
- bounded logs and their digests.

It must not contain a file named or labelled as a complete/publishable CCM without a clear PARTIAL status.

### 6.3 Failed run bundle

If safe to construct:
- failure manifest;
- source identity;
- fatal findings;
- worker exit/timeout information;
- bounded logs and digests;
- non-publishable marker.

If the parent itself crashed or cannot guarantee artifact integrity, no artifact is published; the CI platform's job logs are the only evidence.

## 7. Failure-atomic publication protocol

1. Create a unique temporary output directory for repository, commit, run ID and run attempt.
2. Generate report/receipt/diagnostic files only inside that directory.
3. Validate every file's schema and digest.
4. Generate SHA256SUMS over the exact artifact members.
5. Build one archive in a temporary path.
6. Re-open the archive and verify every member hash and expected filename.
7. Atomically rename the completed archive to the final local output name on the same filesystem.
8. Upload one archive as one CI artifact with a unique run/attempt-specific name.
9. Verify upload success and artifact metadata.
10. Mark job successful only after upload completes.

If any step fails:
- delete/ignore temporary output;
- do not leave a file under the final publishable name;
- return non-zero;
- preserve only bounded diagnostics if safe.

GitHub artifact upload is not a multi-file transactional database. Bundling the report and receipt into one validated archive reduces the risk of a report being uploaded without its matching receipt.

## 8. Stale artifact and concurrency protection

- Never use a shared artifact name such as latest-ccm.
- Include repository, full commit prefix, workflow run ID and run attempt in artifact name.
- Do not overwrite artifacts from earlier runs.
- Do not copy an older report into the current workspace.
- Each job uses a unique output directory.
- Concurrent jobs cannot share mutable report state.
- A rerun creates a new attempt-specific artifact; the prior failed attempt remains distinguishable.
- Retention period must be explicit in workflow configuration and approved separately.
- Do not treat the newest artifact by timestamp as the authoritative report; use exact commit/run/attempt identity.

## 9. Cancellation, retry and idempotency

- Cancellation before complete archive publication results in no publishable CCM.
- An always-run diagnostic upload may upload only a clearly labelled interrupted/partial marker, never a success report.
- Do not retry deterministic parse, schema, binding or digest failures automatically.
- Retry only infrastructure-level failures after preserving the original attempt and using a new attempt ID.
- Parser execution is read-only and idempotent for fixed bytes/config.
- Artifact upload is attempt-scoped; retries must not overwrite an earlier attempt.
- No automatic retry of non-idempotent operations is relevant because PR0 must not perform any.

## 10. Recovery test matrix

| Scenario | Expected status | Expected artifact |
|---|---|---|
| One required file SyntaxError, other files parse | PARTIAL | diagnostic bundle only |
| One optional file unavailable | COMPLETE if no required dependency; otherwise PARTIAL | complete or diagnostic |
| Unsupported required registration | PARTIAL | diagnostic bundle |
| Required source hash mismatch | FAILED | no report; fatal diagnostic if safe |
| Worker timeout | FAILED | failure diagnostics only |
| Worker crash | FAILED | failure diagnostics only |
| Worker emits malformed JSON | FAILED | failure diagnostics only |
| Worker output exceeds limit | FAILED | failure diagnostics only |
| Candidate duplicate ID | FAILED | no publishable CCM |
| Schema validation fails | FAILED | no publishable CCM |
| JCS digest mismatch | FAILED | no publishable CCM |
| SHA256SUMS mismatch | FAILED | no upload |
| Archive verification fails | FAILED | no upload |
| Artifact upload fails | FAILED | no success status |
| Job cancelled before archive complete | CANCELLED | no publishable CCM |
| Concurrent runs | independent | unique attempt artifacts |
| Rerun after deterministic parser failure | same failure unless source/config changes | separate attempt artifact |
| Old artifact present in workspace | ignored/cleaned | current run only |

## 11. Failure precedence and cascade suppression

1. Source commit/tree/blob integrity.
2. Parser config/runtime identity.
3. Worker process safety and isolation.
4. File decode/AST parse.
5. Candidate discovery.
6. Binding/extractor resolution.
7. Cross-file proof graph.
8. Invariant/parity checks.
9. Report schema validation.
10. JCS canonicalization/digest.
11. Artifact archive integrity.
12. Upload/retention confirmation.

An upstream failure marks downstream checks NOT_EVALUATED. Do not emit cascaded zero-count findings from a file that was not parsed.

## 12. Security and privacy controls

- No secrets or environment dumps in artifacts.
- No full source file copies in diagnostics.
- Source excerpts bounded and secret-scanned.
- Paths are repository-relative; no local runner paths.
- Logs are truncated and redacted.
- No learner/student records are read or emitted.
- No provider, database or deployment calls.
- No network access is required for parsing after checkout.
- Artifact archive members are allowlisted; unexpected files block upload.

## 13. Open decisions

- Exact memory limit mechanism on the selected Linux runner.
- Whether per-file workers or small deterministic file batches are more practical; per-file is safer but may add startup overhead.
- Artifact retention period for complete vs diagnostic runs.
- Whether the proof graph is fully included or only a summary plus node/edge digest.
- Whether partial reports are always uploaded or only for parser/source failures.
- Owner approval and PR0 implementation authorization remain pending.

## 14. Next batch

**Batch 281 — PR0 CI Workflow Integration, Permissions, Action Pinning and Artifact Retention Design.**

- Identify the exact current workflow file path from repository tree metadata before any edit.
- Define least-privilege workflow/job permissions and action SHA pinning.
- Specify isolated parser job dependency setup and no-secrets/no-network boundary.
- Define artifact names, retention, concurrency and required status checks.
- Documentation-only; no workflow or source changes.
