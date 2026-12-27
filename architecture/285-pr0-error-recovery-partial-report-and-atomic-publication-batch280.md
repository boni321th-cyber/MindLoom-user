# PR0 Error Recovery, Partial Reports and Failure-Atomic Artifact Publication — Batch 280

**Document ID:** MINDLOOM-ARCH-285  
**Research batch:** 280  
**Status:** IN_RESEARCH / DRAFT — recovery and publication contract; no implementation created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 270–284

---

## 1. Executive result

PR0 must distinguish recoverable evidence gaps from integrity failures. Continuing after a local extractor error is useful for diagnosis, but it must never convert an incomplete scan into a complete inventory.

The pipeline has three outcomes:
- **COMPLETE:** every required source and candidate was processed, all required proofs resolved, invariants pass, report canonicalization succeeds.
- **PARTIAL:** source snapshot is intact, but one or more bounded parser/extractor/proof operations are unresolved or not evaluated; diagnostic report may be retained, but it is not a release-quality inventory.
- **FAILED:** source integrity, parser isolation, report integrity, canonicalization or publication safety failed; no authoritative report is published.

A diagnostic partial report must be explicitly marked and cannot overwrite the last known complete report. Publication is an atomic transaction: stage, validate, fsync where supported, commit immutable artifact, then update a single pointer/manifest.

## 2. Failure taxonomy

### 2.1 Source acquisition and integrity
- Git API/network transient failure;
- commit/tree lookup mismatch;
- missing required path;
- path mode mismatch (symlink/submodule where regular blob expected);
- blob retrieval failure;
- blob SHA mismatch;
- raw SHA-256 mismatch;
- source set drift;
- parser input encoding failure.

### 2.2 Parse and candidate discovery
- syntax error under pinned Python version;
- parser timeout or memory limit;
- recursion/depth limit;
- AST node count limit;
- unknown AST node type;
- candidate detector internal error;
- source span/byte-offset conversion error;
- scope construction error.

### 2.3 Binding and extraction
- unresolved name;
- duplicate/shadowed binding;
- unsupported syntax;
- mutation/alias invalidation;
- extractor exception;
- record identity collision;
- unresolved cross-file relationship;
- proof graph cycle.

### 2.4 Validation and publication
- schema validation failure;
- invariant mismatch;
- canonical serialization failure;
- digest mismatch;
- artifact write/rename failure;
- receipt mismatch;
- pointer update conflict;
- artifact read-back mismatch.

Every failure record includes stable code, phase, source locator (if available), extractor/detector ID, retryability, severity, affected graph descendants and report effect.

## 3. Failure classes and recovery policy

| Class | Example | Continue other files? | Retry? | Report status |
|---|---|---:|---:|---|
| F0 transient acquisition | rate limit, timeout, 5xx | yes, after bounded retry | yes | PARTIAL until resolved |
| F1 source integrity | wrong blob/hash/tree | no for affected snapshot | refetch once, then fail | FAILED |
| F2 source scope drift | missing/new required file | yes for diagnostics only | no blind retry | PARTIAL or FAILED per manifest policy |
| F3 syntax/parse | invalid Python for pinned runtime | yes for other files | no | PARTIAL |
| F4 resource limit | AST/depth/time cap | yes for other files | no automatic larger retry | PARTIAL |
| F5 candidate/extractor unsupported | new syntax, no grammar | yes | no | PARTIAL |
| F6 internal parser defect | unexpected exception/inconsistent counts | no authoritative completion | one isolated diagnostic rerun only | FAILED if non-deterministic or integrity risk |
| F7 invariant/parity failure | router/declaration mismatch | yes for diagnostics | no | PARTIAL |
| F8 canonicalization/schema | invalid report projection/digest | no publication | deterministic local retry only if transient I/O | FAILED |
| F9 publication failure | atomic commit/pointer failure | no pointer change | bounded I/O retry | FAILED |
| F10 isolation breach | import/exec/network/process outside policy | terminate immediately | never | FAILED |

A retry is allowed only where the operation is idempotent and the failure is plausibly transient. A parser logic exception is not "fixed" by repeatedly rerunning it.

## 4. File-level and extractor-level recovery

### 4.1 File-level isolation
Each source file is a bounded unit:
1. acquire immutable blob;
2. verify Git blob ID and raw SHA-256;
3. decode under explicit encoding policy;
4. parse under resource limits;
5. construct AST, scopes and broad candidate ledger;
6. run applicable extractors;
7. validate file-local records and findings;
8. persist only the immutable diagnostic fragment.

If one file fails at stages 3–6, continue other independent files for diagnostic completeness. Mark every dependent extractor/invariant NOT_EVALUATED where the missing file is required.

### 4.2 Extractor-level isolation
Each extractor runs against an immutable candidate subset and explicit dependency nodes:
- exceptions are caught at the extractor boundary;
- the candidate remains in the ledger;
- no partially built record is accepted;
- any record produced before the exception is discarded as an incomplete unit;
- error is recorded with source span and extractor version;
- independent extractors may continue only if they do not depend on the failed node.

### 4.3 Cross-file relationship recovery
Do not substitute missing records with same-named records from another file or branch.
If a required endpoint is missing:
- emit unresolved relationship finding;
- mark dependent invariants NOT_EVALUATED or FAIL according to whether the missing evidence prevents evaluation;
- preserve source evidence from both available sides;
- never infer a relationship from identifier similarity alone.

## 5. Partial report contract

A partial report is a diagnostic artifact, not an authoritative capability inventory.

Required top-level fields:
- report_schema_version;
- report_status = PARTIAL;
- snapshot_commit_sha and tree_sha;
- source_manifest_digest;
- parser/toolchain/extractor configuration digests;
- scan_started_at and scan_completed_at in volatile receipt only;
- completed_files and failed_files;
- extractor coverage matrix;
- candidate classification ledger;
- resolved records and proof graph nodes;
- findings;
- not_evaluated invariants;
- explicit completion_blockers;
- report projection digest.

A partial report must not:
- omit failed files from the manifest;
- represent NOT_EVALUATED as PASS;
- report a resolved count as the total source inventory;
- silently discard candidate nodes;
- update latest-complete pointer;
- be consumed by production routing, engine selection or deployment automation.

## 6. Complete report contract

A complete report requires:
- exact required source manifest and full test-source set;
- all blob identities verified;
- every file parsed under pinned runtime;
- every candidate terminally classified;
- all required records resolved;
- all required proof edges established;
- all required invariants evaluated and passed;
- zero unclassified/not-evaluated required candidates;
- report schema validation;
- canonicalization and digest verification;
- execution receipt bound to exact report digest;
- publication read-back verification.

"Complete" means complete for the declared static source scope only. It does not mean engines work at runtime, capabilities are correct for every learner input, or production is safe.

## 7. Artifact layout and immutable publication

Suggested logical artifact set:
- report.json — canonical report projection;
- receipt.json — execution/toolchain receipt;
- manifest.json — artifact names, lengths, media types and SHA-256 digests;
- diagnostics.jsonl — optional non-authoritative diagnostic events.

Do not publish partial output into the same immutable object name as a complete output.

### 7.1 Staging
- create a unique staging directory/object namespace scoped to one run ID;
- write each artifact to a temporary name;
- validate schema and size before commit;
- calculate hashes from bytes read back, not in-memory serialization buffers;
- verify report digest referenced by receipt;
- ensure all artifact names are within a fixed allowlist.

### 7.2 Commit
- publish immutable versioned artifacts first;
- verify each object by read-back;
- publish the final manifest only after all objects verify;
- update a single latest-complete pointer only after manifest and receipt pass;
- use conditional compare-and-swap / generation precondition to avoid concurrent run overwrite;
- if pointer update fails, retain the immutable run artifacts but do not claim it is latest.

### 7.3 Atomicity model
The storage backend may not support a multi-object transaction. Simulate transaction semantics with:
1. immutable staged objects;
2. immutable manifest as commit marker;
3. conditional pointer update as final visibility step.

Consumers must only read artifacts referenced by a committed manifest. A directory listing or partially uploaded object set is not a committed report.

## 8. No-stale-artifact rules

- A failed run never overwrites a previous complete artifact.
- A partial run receives a distinct run ID and immutable object prefix.
- A newer source commit with failed scan does not cause the old complete report to be relabeled as current.
- Every report includes the source commit/tree; consumers compare it to the expected source revision.
- A pointer can reference a complete report for an older commit, but must clearly expose the commit and must not be treated as current if the expected commit differs.
- Cleanup may delete only uncommitted staging objects older than a conservative retention period; never delete the previous committed report as part of a failed publication.
- Retention/deletion policy is separate from parser execution.

## 9. Cancellation, timeout and crash semantics

### Cancellation
- cancellation request stops new file/extractor work;
- current file may finish only if bounded and safe;
- incomplete fragments remain staging diagnostics;
- report status becomes PARTIAL with cancellation finding;
- no complete pointer update.

### Timeout
- enforce per-file parse budget, per-extractor budget, total wall-clock budget and output-size budget;
- timeouts are not automatically retried with larger limits;
- record configured and observed limits;
- timeout in required source scope blocks COMPLETE.

### Process crash
- incomplete staging run is uncommitted;
- committed immutable objects remain valid;
- no pointer changes until final commit step;
- restart uses a new run ID unless exact idempotent resume protocol is separately proven.

### Host termination
- rely on immutable object commit markers and conditional pointer update;
- never infer success from process exit status alone;
- post-run verifier must re-read manifest, report and receipt.

## 10. Retry policy

Recommended bounded policy:
- transient source fetch: at most 3 attempts with exponential backoff and jitter, respecting provider retry headers;
- blob hash mismatch: one fresh retrieval, then fatal;
- transient artifact storage write/read: at most 3 idempotent attempts;
- parser/extractor exception: no automatic retry;
- deterministic syntax/resource failure: no retry;
- schema/digest mismatch: fail closed; do not publish.

Retries must not multiply API usage without bound. The run receipt records attempt count and retry reason, but volatile retry timestamps are not part of canonical report projection.

## 11. Error/finding registry

| Code | Meaning | Severity |
|---|---|---|
| REC001 | Required source file could not be acquired | blocking |
| REC002 | Git blob/raw hash integrity mismatch | fatal |
| REC003 | Source file parse failure | blocking |
| REC004 | AST/resource limit reached | blocking |
| REC005 | Candidate detector failed | blocking |
| REC006 | Extractor failed for candidate | blocking |
| REC007 | Required relationship unresolved | blocking |
| REC008 | Partial report incorrectly marked complete | fatal |
| REC009 | NOT_EVALUATED invariant represented as PASS | fatal |
| REC010 | Stale/invalidated record reused | fatal |
| REC011 | Report schema validation failed | fatal |
| REC012 | Canonical digest mismatch | fatal |
| REC013 | Artifact read-back mismatch | fatal |
| REC014 | Commit marker/manifest incomplete | fatal |
| REC015 | Latest-complete pointer update conflict | blocking |
| REC016 | Uncommitted staging artifact consumed | fatal |
| REC017 | Cancellation left report marked complete | fatal |
| REC018 | Retry policy exceeded | blocking |
| REC019 | Parser isolation boundary violated | fatal |
| REC020 | Run receipt not bound to report digest | fatal |

## 12. Observability and privacy

Operational diagnostics should include:
- run ID;
- source commit/tree;
- phase and elapsed duration;
- file path and extractor ID;
- stable finding code;
- configured resource limits and observed consumption;
- retry count;
- artifact digest and publication state.

Do not include:
- secrets/environment variables;
- learner data;
- provider prompts/responses;
- raw payloads unrelated to static source evidence;
- access tokens or signed URLs;
- full exception locals or memory dumps.

Exception messages should be normalized and bounded. Stack traces may be retained in restricted CI logs, not canonical report artifacts.

## 13. Acceptance criteria

- [ ] Every failure phase has a stable classification and report effect.
- [ ] File/extractor failures preserve candidate ledger evidence.
- [ ] Independent files/extractors continue only when dependencies permit.
- [ ] Partial reports cannot overwrite or masquerade as complete.
- [ ] NOT_EVALUATED is never PASS.
- [ ] Complete report requires every required source/proof/invariant gate.
- [ ] Publication stages immutable objects and commits via manifest.
- [ ] Latest-complete pointer uses conditional update.
- [ ] Read-back verification binds artifacts to exact digests.
- [ ] Failed/cancelled runs never replace last complete report.
- [ ] Retries are bounded and only used for idempotent transient failures.
- [ ] No secrets or learner data enter report artifacts.
- [ ] No parser code, application module, test fixture or source file is executed.

## 14. Next batch

**Batch 281 — PR0 Resource Budgeting, Complexity Bounds and Denial-of-Service Resistance.**

- Derive a bounded resource model for Git acquisition, source decoding, AST parsing, candidate discovery, graph construction, canonicalization and artifact publication.
- Define limits for file count/size, AST nodes/depth, candidate count, graph nodes/edges, output bytes, wall time and concurrency.
- Specify adversarial source cases and safe failure behavior.
- Keep limits evidence-based; distinguish provisional guardrails from measured production values.
- Documentation-only; no parser, CI, tests, workflow or artifact changes.
