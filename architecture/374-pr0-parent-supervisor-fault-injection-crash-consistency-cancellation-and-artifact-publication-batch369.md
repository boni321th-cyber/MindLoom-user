# PR0 Parent Supervisor Fault-Injection, Crash Consistency, Cancellation and Artifact Publication Protocol — Batch 369

**Document ID:** MINDLOOM-ARCH-374  
**Research batch:** 369  
**Status:** IN_RESEARCH / DRAFT — failure/recovery protocol; no supervisor or runtime implementation  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 367–373

---

## 1. Executive result

The supervisor must be designed for the case where it crashes at the worst possible point: after an operation has taken effect but before its completion record is durable.

The protocol therefore uses:
- an append-only, parent-owned write-ahead journal;
- durable intent and completion records around external side effects;
- a unique run ID and execution nonce;
- at-most-once child launch semantics;
- cgroup/runtime-wide termination and independent verification;
- streaming, bounded stdout/stderr and telemetry collection;
- immutable, unique artifact publication;
- explicit recovery rules that prefer INCOMPLETE over guessing.

Exactly-once test execution cannot be guaranteed across a supervisor crash if the child may have started but the parent lost the acknowledgement. The safe policy is **at-most-once per run ID**: if a child-start intent exists and execution outcome is uncertain, never relaunch under that run ID. Mark it INCOMPLETE, locate/terminate any orphan, and require a new run ID and fresh temporary state for a new attempt.

## 2. Failure model

### 2.1 Failure classes
- supervisor process crash or SIGKILL;
- parent host/VM termination;
- child exception/non-zero exit;
- child hang or deadlock;
- child process/thread descendants remain after main process exit;
- cgroup OOM or resource-limit kill;
- telemetry pipe closure, overflow or consumer failure;
- stdout/stderr flood or reader deadlock;
- source snapshot corruption or write attempt;
- artifact validation failure;
- artifact upload success with parent acknowledgement lost;
- GitHub API rate limit or transient failure;
- workflow cancellation or owner cancellation;
- cleanup failure or runner reuse.

### 2.2 Safety invariants
1. A child cannot start before source, image, host preflight and conformance are verified.
2. A run ID can have at most one child-start attempt.
3. A child-start intent without a trustworthy completion record is ambiguous, not success.
4. A child cannot write the final receipt or artifact.
5. No PASS state exists if telemetry is incomplete or any descendant remains.
6. A timeout kills the whole container/cgroup, not only the immediate Python PID.
7. No automatic retry reuses a previous run ID, RAG DB, audio cache or TMPDIR.
8. Artifact publication is immutable and never overwrites an existing artifact.
9. Cleanup failures remain visible and cannot be converted into PASS.
10. The parent is the only authority that can finalize the run state.

## 3. Parent write-ahead journal

### 3.1 Journal record

Each record contains:
- schema version;
- run ID;
- sequence number;
- previous record hash;
- event type;
- state before/after;
- intent/completion phase;
- monotonic and UTC timestamps;
- operation ID;
- source/tree/policy/image digests relevant to the operation;
- runtime/container/cgroup ID where available;
- result/status and bounded error code;
- record hash.

No secret values or raw child payloads are stored.

### 3.2 Write-ahead rule

For every side effect:
1. append durable *_INTENT record;
2. fsync journal file;
3. perform operation;
4. append *_DONE or *_FAILED record;
5. fsync journal file;
6. checkpoint parent state.

The parent must not perform a non-idempotent side effect before its intent record is durable.

### 3.3 Journal integrity

- Records are append-only.
- Each record hash binds the previous record hash and canonical record bytes.
- A torn final record is detected by length/checksum; do not silently accept it.
- A partial final record may be ignored only if it is provably the last incomplete append and all prior records verify; the run remains INCOMPLETE unless the state can be reconstructed without ambiguity.
- Sequence gaps or hash mismatch invalidate the journal.
- The journal lives outside the child and outside the source snapshot.
- Parent-owned journal files use restrictive permissions and bounded size.

### 3.4 Durability nuance

A file fsync() flushes file data/metadata, but does not necessarily persist the containing directory entry; directory fsync is also needed for durable rename/create semantics. Use same-filesystem staging, file fsync, atomic rename and parent-directory fsync for durable publication. [Linux fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html)

## 4. State transition and recovery table

| State / durable record | Side effect | Recovery rule if parent restarts |
|---|---|---|
| RUN_CREATED | Reserve unique run ID | Resume only before child-start intent |
| SOURCE_FETCH_INTENT | GitHub tree/blob GET | Safe bounded retry of same immutable SHA |
| SNAPSHOT_STAGE_INTENT | Create unique staging directory | Remove incomplete stage; rebuild from pinned tree |
| SNAPSHOT_SEAL_INTENT | Seal and publish source snapshot | Re-verify all blobs/path modes; never trust directory presence |
| IMAGE_VERIFY_INTENT | Resolve immutable image digest | Re-check digest; no tag-based substitution |
| PREFLIGHT_INTENT | Host/runtime checks | Re-run read-only preflight; no test child |
| CONFORMANCE_START_INTENT | Launch disposable policy probe | Find by run label; terminate if uncertain; do not launch tests |
| CONFORMANCE_DONE | Record policy result | Continue only if PASS and receipt verified |
| CHILD_START_INTENT | Create test container exactly once | Query runtime by unique run ID; if uncertain, kill and mark INCOMPLETE; never relaunch same run |
| CHILD_ID_OBSERVED | Container/cgroup identity durable | Resume monitoring or kill on cancellation |
| CHILD_EXIT_INTENT | Child expected to stop | Verify runtime/container and cgroup empty |
| CHILD_EXITED | Exit/signal/OOM recorded | Continue only if event streams are complete |
| EVENT_STREAM_FINALIZED | Event counts/hash root recorded | Re-verify all records; any gap -> INCOMPLETE |
| RECEIPT_VERIFY_INTENT | Validate source/policy/exit/telemetry | Re-run deterministic validation against parent-owned data |
| RECEIPT_VERIFIED | Final report content fixed | Continue to publication |
| ARTIFACT_PUBLISH_INTENT | Upload immutable artifact | Query by unique run/artifact identity; verify digest or mark orphan/conflict |
| ARTIFACT_PUBLISHED | Artifact ID/digest recorded | Verify artifact identity; no overwrite |
| CLEANUP_INTENT | Remove container/tmp/cgroup/snapshot | Reconcile all resources; destroy ephemeral host if uncertain |
| CLEANED | Cleanup report durable | Terminal COMPLETE only if every prior gate passed |

## 5. Child launch and at-most-once semantics

### 5.1 Idempotency keys

Separate:
- request_key: deterministic digest of repository, commit, tree, source manifest, test suite, runtime image, dependency lock and policy digests;
- run_id: unique identifier for one attempt;
- execution_nonce: random parent-generated value bound to one child launch.

The request key prevents duplicate concurrent requests from accidentally launching duplicate children. The run ID identifies one attempt. The execution nonce ties the runtime container label, journal and telemetry to that attempt.

### 5.2 Launch rule

- Acquire a parent-side lease for the request key.
- Refuse a second active launch for the same request key.
- Write and fsync CHILD_START_INTENT.
- Create the OCI child with labels containing run ID, request key digest and policy digest.
- Immediately persist container ID and cgroup path.
- Start event collection before allowing test entrypoint execution.
- If the runtime response is lost, query by unique label and inspect the cgroup; do not blindly start a second child.

### 5.3 Ambiguous start

If the journal contains CHILD_START_INTENT but lacks a verified CHILD_ID_OBSERVED:
- query the OCI runtime for matching run labels;
- inspect the dedicated cgroup for processes;
- if a matching child exists, terminate it and mark INCOMPLETE;
- if no child is found, still mark INCOMPLETE unless the runtime can prove that creation never occurred;
- do not relaunch under the same run ID;
- any later attempt uses a new run ID, new nonce, fresh TMPDIR, RAG DB, audio cache and source snapshot verification.

This avoids duplicate test side effects and misleading exactly-once claims.

## 6. Output and telemetry streaming

### 6.1 Concurrent drain

The parent must drain stdout and stderr concurrently with telemetry. Reading one pipe while the other fills can deadlock the child.

Use bounded streaming readers:
- stdout reader;
- stderr reader;
- Python audit-event reader;
- OS telemetry reader;
- supervisor/runtime event reader.

Do not buffer unbounded output in memory. Python 3.12 documents that communicate() buffers captured output in memory and can deadlock if a pipe fills when the wrong API is used. It also documents that a timeout from communicate() does not kill the child automatically; cleanup must explicitly terminate and drain. [Python 3.12 subprocess documentation](https://docs.python.org/3.12/library/subprocess.html)

### 6.2 Output limits

- Set independent byte limits for stdout and stderr.
- Set an event-count and event-byte limit for telemetry.
- Continue draining after a limit is crossed so the child cannot block on a full pipe.
- Stop the child when a hard output/event limit is exceeded.
- Record truncation and overflow separately.
- A truncated test report or lost telemetry makes the run INCOMPLETE.
- Do not silently discard events and continue as if the receipt were complete.

### 6.3 Telemetry backpressure

- Parent reader must be active before child entrypoint.
- Use a bounded queue between readers and journal writer.
- If the queue is near capacity, apply backpressure or terminate according to policy.
- If any event is dropped, mark telemetry incomplete and kill the child.
- Never block the event hook indefinitely in a way that can deadlock the test process.
- Parent records the last contiguous sequence number and event count.

## 7. Timeout, cancellation and whole-cgroup termination

### 7.1 Deadline

- Use a monotonic parent deadline, not wall-clock time.
- Start the deadline before child creation so launch/setup cannot escape the total budget.
- Distinguish preflight timeout from test-child timeout.
- On timeout, stop new work and persist TIMEOUT_INTENT.

### 7.2 Graceful stop then hard kill

1. Request graceful container stop / SIGTERM.
2. Wait a short, policy-defined grace interval while continuing to drain all event/output pipes.
3. If any process remains, kill the entire child cgroup/container, not only the main Python PID.
4. On cgroup v2, use cgroup.kill where the parent has a valid delegated cgroup and the controller is supported. Kernel documentation states that writing 1 to cgroup.kill kills processes in the cgroup and descendants, including concurrent fork handling.
5. Verify cgroup.procs is empty and runtime reports stopped.
6. Reap the direct child and finalize all pipes.
7. Record termination signal, OOM/timeout reason and residual-process check.

[Linux cgroup v2 cgroup.kill](https://docs.kernel.org/admin-guide/cgroup-v2.html)

If the host lacks a reliable whole-cgroup kill mechanism or runtime-wide equivalent, it is not suitable for this probe.

### 7.3 Cancellation

- Owner/workflow cancellation sets a durable cancellation intent.
- If child has not started, stop before launch.
- If child is running, terminate and verify the full cgroup.
- Do not publish PASS for a cancelled run.
- Preserve only the minimal parent-owned failure/cancellation receipt.
- Cleanup is mandatory before the runner can be reused; preferred runner is ephemeral and destroyed after cancellation.

### 7.4 OOM

- Observe cgroup memory.events, memory.peak, exit signal and runtime status.
- Classify OOM separately from a test assertion failure.
- Preserve resource metrics and partial logs with INCOMPLETE/OOM status.
- Do not automatically retry with larger memory; a new policy version and explicit decision are required.

## 8. Artifact publication protocol

### 8.1 Local durable publication

1. Build the final report from parent-owned verified data.
2. Validate schema, source/policy/image identity, event chain, exit state, redaction and size.
3. Write to a unique temporary file in the same filesystem as the final artifact directory.
4. Create with exclusive/no-follow semantics and restrictive mode.
5. Flush and fsync the file.
6. Publish using an atomic no-overwrite rename (e.g. renameat2 with RENAME_NOREPLACE where supported).
7. Fsync the containing directory.
8. Re-open the final artifact and verify SHA-256.
9. Append and fsync ARTIFACT_PUBLISHED.

Linux rename() is atomic within a filesystem, but may replace an existing destination; renameat2(RENAME_NOREPLACE) can prevent overwrite where supported. The destination filesystem and runtime support must be verified. [Linux rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html)

### 8.2 GitHub artifact upload

If a validated report is uploaded:
- use a unique artifact name containing run ID and source/policy digest prefix;
- set explicit retention days according to the report's data classification;
- record artifact ID and returned digest;
- never upload the source snapshot, .git, secrets, raw telemetry payloads or learner data;
- do not attempt to overwrite an existing artifact name;
- if upload outcome is ambiguous, query artifact metadata and compare digest before deciding;
- keep upload credentials in parent only.

GitHub artifact actions expose artifact IDs and retention controls; artifacts have service-side size/retention constraints. The upload action documents that zipped artifact uploads do not preserve original file permission bits, so any package requiring mode preservation must be archived explicitly. The PR0 report is data-only and does not need executable file modes. [actions/upload-artifact documentation](https://github.com/actions/upload-artifact/blob/main/README.md)

### 8.3 Artifact publication ambiguity

If parent crashes after upload but before recording success:
- query artifact listing for the unique artifact name/run ID;
- if exactly one artifact exists and its digest matches the expected report, record it as published;
- if no artifact exists, mark INCOMPLETE unless the upload service confirms no upload was accepted;
- if multiple or conflicting artifacts exist, mark ARTIFACT_CONFLICT and do not overwrite;
- do not upload a different report under the same artifact identity.

## 9. Cleanup protocol

Cleanup order:
1. stop child container;
2. kill remaining cgroup processes;
3. verify no child PID/task remains;
4. drain and close event/output pipes;
5. detach mounts and remove container runtime state;
6. remove cgroup after it is empty;
7. remove TMPDIR/RAG DB/audio cache;
8. remove staging snapshot and final snapshot according to retention policy;
9. remove temporary artifact files;
10. fsync cleanup journal and record cleanup result;
11. destroy ephemeral runner if any cleanup step is uncertain.

Cleanup is idempotent. Every deletion is scoped to a parent-owned run directory and verified inode/device identity. Never recursively delete a path derived only from untrusted child output.

## 10. Fault-injection catalogue

| ID | Injected failure | Expected result |
|---|---|---|
| FI01 | Parent crashes before child-start intent | Safe NOT_RUN recovery |
| FI02 | Parent crashes after child-start intent before runtime response | INCOMPLETE; query runtime; never relaunch same run |
| FI03 | Parent crashes after container ID observed | Recovery locates child, terminates or monitors it |
| FI04 | Child exits while parent reader is blocked | Concurrent drain completes; no deadlock |
| FI05 | Child floods stdout | Reader drains; cap reached; child stopped; INCOMPLETE |
| FI06 | Child floods telemetry | Event overflow; child stopped; INCOMPLETE |
| FI07 | Parent event writer crashes | Child stopped; journal integrity failure |
| FI08 | Child spawns descendant then main exits | cgroup remains populated; whole-cgroup cleanup required |
| FI09 | SIGTERM ignored by child | Grace expires; cgroup kill |
| FI10 | Parent receives workflow cancellation | Durable cancellation; stop child; cleanup |
| FI11 | Child OOM killed | OOM state, metrics, no PASS |
| FI12 | Parent loses runtime API response | Query by run label; no duplicate launch |
| FI13 | Artifact local write interrupted | No final artifact; temp cleanup |
| FI14 | Crash after artifact fsync before rename | No published artifact |
| FI15 | Crash after rename before directory fsync | Recovery verifies target; if durability uncertain, INCOMPLETE |
| FI16 | Artifact target already exists | No-overwrite conflict |
| FI17 | Crash after GitHub upload before receipt | Query artifact identity/digest; no blind re-upload |
| FI18 | Cleanup fails to remove cgroup | Destroy ephemeral runner; INCOMPLETE |
| FI19 | Duplicate workflow delivery | Request-key lease prevents concurrent duplicate |
| FI20 | Retry attempted with same run ID | Reject |
| FI21 | Retry with new run ID but stale TMPDIR | Reject; new isolated temp state required |
| FI22 | Parent wall clock changes | Monotonic deadline unaffected |
| FI23 | Child exits 0 but telemetry has a sequence gap | INCOMPLETE |
| FI24 | Artifact upload completes but secret scan fails | Do not publish or mark accepted; quarantine/delete if possible |

## 11. State and finding codes

Supervisor states:
- CREATED
- AUTHORIZATION_CHECKED
- SOURCE_VERIFIED
- SNAPSHOT_SEALED
- IMAGE_VERIFIED
- HOST_PREFLIGHTED
- CONFORMANCE_PASSED
- CHILD_START_INTENT
- CHILD_RUNNING
- CHILD_STOPPING
- CHILD_EXITED
- EVENTS_FINALIZED
- RECEIPT_VERIFIED
- ARTIFACT_PUBLISH_INTENT
- ARTIFACT_PUBLISHED
- CLEANUP_RUNNING
- CLEANED
- COMPLETE
- FAILED / INCOMPLETE / CANCELLED / TIMEOUT / OOM

Findings:
- SUP011 — journal record missing or hash chain invalid.
- SUP012 — side effect occurred without durable intent record.
- SUP013 — child may have started but launch outcome is ambiguous.
- SUP014 — duplicate child launch attempted for same run ID.
- SUP015 — child descendant remains after main process exit.
- SUP016 — timeout killed only direct PID, not entire cgroup.
- SUP017 — stdout/stderr reader deadlock or unbounded buffering.
- SUP018 — telemetry queue overflow or event loss.
- SUP019 — cancellation did not stop the child.
- SUP020 — OOM misclassified as test failure.
- SUP021 — artifact overwritten or duplicate identity reused.
- SUP022 — artifact published before receipt validation.
- SUP023 — artifact upload outcome ambiguous and not reconciled.
- SUP024 — cleanup failed or stale cgroup/tmp data remains.
- SUP025 — retry reused run ID or temp state.
- SUP026 — parent published PASS despite incomplete telemetry/cleanup.

## 12. Acceptance gates

- [ ] Parent journal is append-only, hash-chained and durable.
- [ ] Every non-idempotent side effect has a durable intent before execution.
- [ ] Child launch is at-most-once per run ID.
- [ ] Ambiguous child start never triggers automatic relaunch.
- [ ] stdout, stderr and telemetry are drained concurrently and bounded.
- [ ] Output/event overflow terminates the child and prevents PASS.
- [ ] Timeout/cancellation kills the whole container/cgroup and verifies it is empty.
- [ ] OOM and test failure are distinct states.
- [ ] Parent crash recovery handles every FI01–FI24 case.
- [ ] Local artifact publication is same-filesystem, fsynced, atomic and no-overwrite.
- [ ] GitHub artifact names are unique and retention is explicit.
- [ ] Artifact digest and ID are parent-recorded and verified.
- [ ] Cleanup is idempotent and no untrusted child path controls deletion.
- [ ] Any uncertainty yields INCOMPLETE, never guessed success.
- [ ] No supervisor, workflow, runtime, test, dependency, source or deployment changes in this batch.

## 13. References

1. Python 3.12 subprocess timeout/pipe behavior: https://docs.python.org/3.12/library/subprocess.html
2. Linux cgroup v2 cgroup.kill: https://docs.kernel.org/admin-guide/cgroup-v2.html
3. Linux fsync(2) and directory durability: https://man7.org/linux/man-pages/man2/fsync.2.html
4. Linux rename(2) / renameat2 no-overwrite behavior: https://man7.org/linux/man-pages/man2/rename.2.html
5. GitHub Actions artifact IDs/retention: https://github.com/actions/upload-artifact/blob/main/README.md

## 14. Next batch

**Batch 370 — PR0 End-to-End Supervisor Acceptance Matrix, Run Identity, Concurrency and Reproducibility Contract.**

- Consolidate source snapshot, host preflight, conformance, child, telemetry, receipt and artifact gates into one end-to-end state/acceptance matrix.
- Define run-key concurrency, duplicate workflow delivery and deterministic rerun semantics.
- Define which report fields are deterministic versus run-specific and how two clean runs are compared.
- Specify final release evidence and the exact NO-GO to GO transition.
- Documentation-only; no supervisor, workflow or runtime execution.
