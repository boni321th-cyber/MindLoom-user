# PR0 Error Recovery, Partial Reports and Failure-Atomic Publication — Supplementary Research Addendum 001

**Document ID:** MINDLOOM-ARCH-ADD-001  
**Classification:** Supplementary research addendum 001; does not advance the batch sequence  
**Status:** IN_RESEARCH / DRAFT — failure semantics and publication protocol; no implementation created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Related scope:** PR0 source inventory, evidence graph, report integrity and security architecture.

---

## 1. Executive result

PR0 must distinguish a useful diagnostic result from a valid authoritative inventory. A parser crash, source-integrity failure, incomplete manifest, unresolved required syntax or failed invariant must never be converted into a successful report merely because a JSON file was written.

The recommended protocol has five properties:
1. **Failure is explicit:** each stage has a defined terminal state and failure class.
2. **Partial is non-authoritative:** partial evidence may be retained for diagnosis but cannot satisfy a completeness gate.
3. **Publication is failure-atomic:** consumers see either one complete validated generation or no new generation; they never see a mixture of files from different runs.
4. **Last-known-good is preserved:** a failed/cancelled run never replaces a previous valid report.
5. **No stale success:** every artifact is bound to the exact commit, tree, source manifest, parser config, run ID and report digest.

This design does not promise power-loss durability on every filesystem/platform. Atomic rename semantics, file flushes, directory synchronization and Windows behavior must be tested on the supported runner matrix. Python documents os.replace as atomic on POSIX when successful and warns that cross-filesystem moves may fail; this is not a universal durability guarantee. See https://docs.python.org/3/library/os.html#os.replace.

## 2. Report states and authority

### 2.1 Report status

| Status | Meaning | May replace last-known-good? | May satisfy CI gate? |
|---|---|---:|---:|
| COMPLETE | All required source, candidate, proof, invariant and schema gates pass | yes, after publication validation | yes |
| PARTIAL | Diagnostic evidence exists, but one or more required records/proofs are unresolved or not evaluated | no | no |
| FAILED | Integrity, parser, graph, schema, digest or execution failure | no | no |
| CANCELLED | User/runner cancellation before a complete report was committed | no | no |
| TIMED_OUT | A bounded stage exceeded its deadline | no | no |
| INTERRUPTED | Process/runner terminated before finalization | no | no |

COMPLETE is a report-level claim, not a claim that MindLoom production is correct or that all capability outputs are correct. PR0 inventories static source and test references only.

### 2.2 Diagnostic artifact status

A diagnostic bundle can be retained for PARTIAL, FAILED, CANCELLED or TIMED_OUT runs if it passes its own schema, size and privacy checks. It must carry:
- authoritative: false;
- terminal report status;
- exact failed stages and finding IDs;
- source snapshot identity;
- explicit list of records not evaluated;
- a separate diagnostic digest.

A diagnostic bundle must never reuse the canonical filename or immutable identity of a COMPLETE report.

### 2.3 Last-known-good semantics

- Keep the most recent valid COMPLETE generation unchanged while a new run is in progress.
- Failed and partial generations may be retained under unique run-scoped diagnostic paths.
- A failed run must not delete, truncate or overwrite the last-known-good report.
- The consumer-facing current pointer changes only after a new COMPLETE generation passes post-write validation.
- If no COMPLETE report exists, the pointer remains absent; do not synthesize an empty report.

## 3. Failure taxonomy

| Code | Failure | Stage | Recovery |
|---|---|---|---|
| REC001 | Required source path missing | acquisition | stop authoritative run; report manifest mismatch |
| REC002 | Git tree/blob/hash mismatch | acquisition | fatal; reacquire exact commit once, then fail |
| REC003 | Source decode/parse error | parse | retain file diagnostic; report PARTIAL/FAILED per required-file policy |
| REC004 | AST/resource limit exceeded | parse | stop that file; no unbounded retry |
| REC005 | Candidate detector internal exception | discovery | fail affected file/extractor; preserve traceback only in restricted logs |
| REC006 | Extractor contract exception | extraction | mark affected candidate NOT_EVALUATED; report PARTIAL |
| REC007 | Binding/proof dependency unresolved | proof | PARTIAL; never guess |
| REC008 | Graph cycle or invalid edge | graph | FAILED for proof-DAG integrity |
| REC009 | Invariant mismatch | verification | PARTIAL or FAILED depending on invariant class |
| REC010 | Report schema validation failed | projection | FAILED; no canonical publication |
| REC011 | Canonicalization/digest mismatch | digest | FAILED; no canonical publication |
| REC012 | Temp write/flush/close failure | staging | discard incomplete staging generation |
| REC013 | Atomic replace/commit failure | publication | preserve old pointer; mark publication failed |
| REC014 | Disk full/quota exceeded | staging | stop writes; retain old generation |
| REC015 | Permission/lock failure | publication | bounded retry only if transient and safe |
| REC016 | Timeout | any stage | terminate bounded work; no success report |
| REC017 | Cancellation | any stage | stop at safe checkpoint; no current-pointer change |
| REC018 | Process/runner crash | any stage | incomplete staging remains untrusted and is never auto-promoted |
| REC019 | Stale artifact discovered | collection | reject; quarantine/delete only within run-owned staging |
| REC020 | Diagnostic artifact privacy/size gate failed | diagnostic | suppress artifact; retain minimal safe failure metadata |
| REC021 | Concurrent run commit conflict | publication | compare generation identity; reject stale writer |
| REC022 | Artifact upload/retention failure | CI handoff | report CI publication failure; local report remains separately identified |
| REC023 | Cleanup failure | cleanup | warning; never convert successful validated report into failure unless unsafe residue is exposed |
| REC024 | Unknown exception | any stage | FAILED with opaque error ID; restricted logs only |

Never expose secrets, environment values, tokens, private paths or raw learner content in public diagnostic artifacts.

## 4. Stage state machine

Each stage has exactly one state:
- NOT_STARTED
- RUNNING
- SUCCEEDED
- PARTIAL
- FAILED
- CANCELLED
- TIMED_OUT
- NOT_EVALUATED

Allowed transitions:
- NOT_STARTED → RUNNING or NOT_EVALUATED
- RUNNING → SUCCEEDED, PARTIAL, FAILED, CANCELLED or TIMED_OUT
- terminal states cannot transition to success
- retry creates a new attempt record; it does not rewrite a prior attempt's terminal state

A downstream stage may run only when all mandatory dependencies are SUCCEEDED. Diagnostic-only downstream work may run on PARTIAL inputs only when the stage explicitly declares that it is safe and marks every output non-authoritative.

A parser exception must not be caught and converted into an empty candidate list. Empty output is valid only when the source was successfully parsed and the candidate detector completed with zero candidates.

## 5. Failure propagation policy

### 5.1 Required vs optional evidence

- Missing required application source: no COMPLETE report.
- Missing required test file: test-source-set mismatch; no COMPLETE report.
- Optional dependency import in a test: static test reference may still be inventoried; runtime test outcome is outside PR0.
- Unsupported relevant syntax: PARTIAL, not an empty result.
- Non-required, explicitly out-of-scope file: record exclusion reason; do not block completeness.
- Any unresolved required source-to-record proof: PARTIAL.
- Proof graph integrity failure, source hash mismatch, canonical digest mismatch or invalid report schema: FAILED.

### 5.2 Fail-fast versus collect-more-diagnostics

Fail fast for:
- wrong commit/tree or blob hash;
- source path traversal/symlink escape;
- parser process isolation violation;
- hard memory/CPU/file-size cap;
- report schema/canonicalization failure;
- proof DAG integrity failure.

Continue collecting independent diagnostics for:
- one file parse failure where remaining files are safe to parse;
- an unsupported extractor candidate;
- a local invariant mismatch;
- one test module missing from the dynamic test set.

A failed required file makes the final report PARTIAL/FAILED, even if the rest of the source scan completes.

## 6. Resource bounds and cancellation

Every phase must have explicit limits, configured centrally and included in the parser config digest:
- maximum source bytes per file;
- maximum total source bytes;
- maximum AST nodes per file and total;
- maximum candidate count;
- maximum proof graph nodes and edges;
- maximum diagnostic bytes;
- maximum wall-clock time per file and whole run;
- maximum retries per operation;
- maximum retained diagnostic generations.

Limits must be evidence-based and calibrated against the actual pinned source set. Do not invent arbitrary limits and then claim production suitability.

Cancellation checkpoints:
1. before acquiring each file;
2. after hash verification;
3. between AST parse and traversal;
4. between candidate discovery and each extractor group;
5. between proof graph stages;
6. before report projection;
7. before publication commit.

If cancellation arrives during an uninterruptible operation, terminate at the next safe checkpoint. Do not publish a COMPLETE result after cancellation has been observed.

## 7. Retry policy

Retries are allowed only for idempotent operations with a classified transient failure.

| Operation | Retry? | Rule |
|---|---|---|
| Fetch immutable Git blob by commit/path | bounded, yes | same commit/path; verify hash each time |
| Parse source bytes | no | deterministic; same bytes/config should reproduce same result |
| Candidate discovery/extraction | no blind retry | internal exception is defect; preserve failure |
| Pure invariant computation | no | deterministic; rerun only as a new attempt for diagnosis |
| Temp file creation/write | bounded for transient OS errors | new unique staging file; never append to failed file |
| fsync/close | no blind retry | uncertain durability; discard generation and fail |
| atomic pointer replace | bounded only for known transient sharing/lock error | verify old pointer unchanged before retry |
| Artifact upload | bounded if action documents retry semantics | immutable unique artifact name; verify digest after download |
| cleanup | best effort | no effect on report authority |

No retry may reuse a partial buffer or append to a previous run's output.

## 8. Failure-atomic artifact publication

### 8.1 Why one-file atomic replacement is insufficient

The report bundle includes multiple mutually dependent files (canonical report, manifest, digest receipt and optional execution receipt). Replacing them one by one creates windows where consumers can read mixed generations.

The commit unit must therefore be a generation, not an individual file.

### 8.2 Recommended generation layout

audit-output/
  generations/
    <run-id>-<report-digest>/
      report.json
      manifest.json
      digest.txt
      execution-receipt.json
  diagnostics/
    <run-id>/
      partial-report.json
      failure.json
  CURRENT

- Each generation directory is unique and immutable after publication.
- All files in a generation reference the same run ID, commit/tree, parser config and report digest.
- CURRENT is a small manifest/pointer naming one validated generation and its digest.
- Consumers read CURRENT once, validate the referenced generation manifest and digest, then read only files in that generation.
- Consumers must not enumerate the newest directory or select by modification time.

### 8.3 Staging protocol

1. Allocate a cryptographically unpredictable run ID and a unique staging directory under the same filesystem as generations/.
2. Acquire source snapshot and build the report entirely in memory or in staging; never write directly to CURRENT or the last-known-good generation.
3. Serialize with the approved canonicalization profile; validate schema and cross-file consistency.
4. Write each artifact to a new file using exclusive creation; reject path traversal and unexpected symlinks.
5. Flush application buffers; close each file; compute hashes from the bytes actually staged.
6. Re-open and verify every staged file, manifest reference and report digest.
7. Ensure all files are complete before the generation becomes visible.
8. Rename the complete staging directory to its immutable final generation name on the same filesystem.
9. Validate the final generation again by reading it from its final path.
10. Write a new temporary CURRENT manifest in the same directory as CURRENT; flush and validate it.
11. Replace CURRENT with the new manifest using the platform's supported atomic replacement primitive.
12. Re-open CURRENT and verify it points to the expected generation and digest.
13. Only then mark the run PUBLISHED/COMPLETE.
14. Cleanup temporary files owned by this run; cleanup failure is a separate warning.

A failure before step 11 leaves CURRENT unchanged. A failure after the replace but before confirmation requires read-back reconciliation: if CURRENT points to the verified generation, publication succeeded; if it points elsewhere or is unreadable, do not guess—mark publication indeterminate and preserve both generations for inspection.

### 8.4 Atomicity versus durability

Atomic namespace replacement and crash durability are different properties.

- Python's os.replace documentation states that a successful replacement is atomic on POSIX; it may fail across filesystems.
- The staging directory and final generation must be on the same filesystem.
- POSIX implementations may require fsync of file contents and the containing directory for stronger crash durability; the exact guarantees depend on filesystem and storage stack.
- Windows replacement/sharing semantics differ and must be verified on supported Windows runners.
- Network filesystems, mounted volumes and ephemeral CI workspaces may provide different guarantees.
- If the platform cannot guarantee the required semantics, use an immutable artifact upload plus a verified manifest rather than claiming local crash-atomicity.

No universal cross-platform atomic directory transaction is assumed.

## 9. Multi-file publication alternative for CI

For CI, prefer one immutable archive containing the complete validated generation, plus a small manifest/digest:
- package only after all local validation gates pass;
- upload under a unique run/commit/config identity;
- never reuse a mutable artifact name for a different report generation;
- download in a verification job and recompute hashes;
- reject missing, duplicate or unexpected files;
- publish the CI success output only after verification.

GitHub documents workflow artifacts as outputs retained after a workflow run and distinguishes artifacts from dependency caches. Artifact retention is configurable and bounded; therefore the artifact is evidence storage, not permanent source of truth. See https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts and https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository.

For provenance, the execution receipt may be modeled as an in-toto attestation-style statement that binds a subject artifact to a predicate describing the run. SLSA provenance similarly describes where, when and how an artifact was produced. PR0 should adopt these concepts without claiming a SLSA level or implementing a signing system prematurely. See https://github.com/in-toto/attestation and https://slsa.dev/spec/v1.2/provenance.

## 10. Canonicalization and digest rules

- Canonical report content and volatile execution metadata must be separate.
- JCS is an option only if the report stays within its I-JSON/IEEE-754 constraints and every implementation follows the same string/number rules.
- JCS does not normalize Unicode strings; do not silently normalize source-derived identifiers.
- Large integers, byte offsets, timestamps with precision requirements and 64-bit identifiers should be represented in a schema-defined string form where JCS interoperability requires it.
- Reject duplicate JSON object keys before canonicalization.
- Reject NaN, Infinity and values outside the selected JSON profile.
- Hash canonical bytes with SHA-256 and domain separation, for example distinct prefixes for report, manifest and execution receipt.
- The digest field must not be included recursively in the bytes it hashes; define the exact projection to avoid self-reference.
- Record canonicalization implementation/version and test-vector suite in parser config and execution receipt.

RFC 8785 defines JCS as a deterministic, hashable JSON representation and specifies I-JSON constraints, deterministic property sorting and unchanged Unicode string data. It is an Informational RFC, not an Internet Standards Track specification. See https://www.rfc-editor.org/rfc/rfc8785.html.

## 11. Concurrency and stale-writer protection

Two runs may target the same audit-output directory.

Required:
- each run writes to a unique staging/generation name;
- CURRENT update uses compare-before-commit against the generation observed at run start, or an equivalent lock/CAS protocol;
- a slower older run cannot replace a newer report for a different source snapshot;
- CURRENT includes source commit/tree and parser-config digest;
- consumers compare expected commit/config against CURRENT before accepting it;
- a stale run may retain its immutable generation for diagnostics but cannot publish it as current;
- locks have owner/run ID and bounded stale-lock recovery; never delete a lock solely because it is old without checking owner/process state.

Finding codes:
- PUB001 — staging path is not on target filesystem.
- PUB002 — incomplete generation attempted publication.
- PUB003 — staged file digest mismatch.
- PUB004 — generation manifest references missing/extra file.
- PUB005 — CURRENT replacement failed.
- PUB006 — CURRENT read-back does not match committed generation.
- PUB007 — concurrent/stale writer rejected.
- PUB008 — previous COMPLETE generation was modified or lost.
- PUB009 — publication durability not established for platform.
- PUB010 — consumer selected a generation without validating CURRENT/manifest/digest.

## 12. Stale and orphaned artifact handling

- Staging directories include run ID, creation receipt and owner identity.
- An incomplete staging directory is never considered a generation.
- Orphan cleanup may delete only directories with a valid PR0 staging marker, under the exact output root, and only after checking that no live run owns them.
- Unknown files, symlinks or unexpected paths are not recursively deleted.
- Old immutable generations are retained according to an explicit retention policy; never delete the current or last-known-good generation.
- Diagnostic artifacts are size-limited, scrubbed and retained separately.
- If cleanup cannot safely establish ownership, leave the orphan and emit REC023/PUB finding.

## 13. Crash and interruption matrix

| Failure point | Expected visible state | Recovery |
|---|---|---|
| Before staging | CURRENT unchanged | start new run |
| During source acquisition | CURRENT unchanged | discard partial source set; reacquire |
| During AST/extraction | CURRENT unchanged | diagnostic only |
| During report serialization | CURRENT unchanged | discard incomplete staged report |
| During file writes | CURRENT unchanged | discard incomplete generation |
| After staged files verified, before generation rename | CURRENT unchanged | verify/reuse only within same run or discard |
| After generation rename, before CURRENT update | old CURRENT unchanged; orphan immutable generation | verify and retain as uncommitted |
| During CURRENT temp write | old CURRENT unchanged | discard temp pointer |
| During CURRENT replace | platform-dependent outcome | read-back reconcile; never infer |
| After replace, before success receipt | CURRENT may point new generation | verify pointer/generation/digests; issue receipt if exact |
| During cleanup | published generation remains valid | cleanup warning |

## 14. Acceptance tests to implement only after approval

- [ ] Inject failure at every stage boundary; CURRENT remains last-known-good until commit.
- [ ] Simulate disk full, permission denied, temp creation failure, short write and close failure.
- [ ] Corrupt one staged file before final validation; publication rejected.
- [ ] Delete/add unexpected file in staged generation; manifest mismatch rejected.
- [ ] Simulate process termination before and after generation rename.
- [ ] Simulate termination during CURRENT replacement and verify read-back reconciliation.
- [ ] Run concurrent old/new snapshots; stale writer cannot overwrite newer pointer.
- [ ] Run on supported Linux and Windows filesystems; document exact semantics.
- [ ] Verify partial/failed artifacts cannot be accepted by the COMPLETE consumer.
- [ ] Verify no stale report from a prior run is selected by directory timestamp.
- [ ] Verify cleanup cannot escape the owned staging root or follow symlinks.
- [ ] Verify digest recomputation after artifact download.
- [ ] Verify source-derived Unicode and large integer fields follow the declared canonicalization profile.
- [ ] Verify diagnostic redaction and size limits.
- [ ] Verify a clean full run and a reloaded published generation produce identical canonical report bytes.

These are future acceptance requirements, not tests currently run or created.

## 15. Open decisions

- Whether the initial implementation needs a local CURRENT pointer at all, or can rely on a single immutable archive in CI.
- Exact supported OS/filesystem matrix and durability level.
- Whether diagnostic partial reports are retained by default or only on explicit CI failure.
- Maximum number/age of retained immutable generations.
- Whether execution receipts are unsigned initially or use CI identity/signing infrastructure later.
- Whether JCS is selected after a cross-language compatibility spike; do not assume Python's default json.dumps is JCS.
- Exact transient error allowlist for Windows file sharing and CI artifact upload.

## 16. **Next batch**

Batch 356 — Continue the PR0 source inventory and evidence-closure sequence.


**Batch 281 — PR0 Report Schema, Canonical Projection and Evidence/Diagnostic Separation.**

- Define the canonical report schema, versioning and required/optional fields.
- Separate authoritative evidence, findings, diagnostic metadata and execution receipts.
- Specify strict duplicate-key, number, Unicode and ordering behavior.
- Define compatibility rules and schema migration/version negotiation.
- Documentation-only; no parser, tests, workflow or artifact changes.
