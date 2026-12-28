# PR0 Evidence Cache Safety, Deterministic Replay and Resource-Bounded Incremental Processing — Batch 327

**Document ID:** MINDLOOM-ARCH-332  
**Research batch:** 327  
**Status:** IN_RESEARCH / DRAFT — cache, replay and resource-control specification; no implementation  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned main baseline:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 328–331

---

## 1. Executive result

Incremental processing is safe only when cache identity is bound to every input that can change the result. A cache keyed only by filename or commit SHA is insufficient.

This batch defines:
- stage-specific cache keys;
- cache namespace and poisoning controls;
- deterministic replay conditions;
- resource-budget parameters and calibration rules;
- checkpoint/recovery behavior;
- explicit PARTIAL reporting when a file or stage cannot be processed.

No cache, parser, report generator, dependency, test or CI workflow was implemented.

## 2. Processing pipeline and cache boundaries

The report-only pipeline is:

1. source snapshot resolution;
2. Git tree traversal;
3. path classification;
4. raw blob acquisition and hashing;
5. Python AST parse;
6. broad candidate discovery;
7. exact extractor resolution;
8. binding/proof graph construction;
9. cross-file reconciliation;
10. report validation;
11. deterministic serialization;
12. evidence receipt publication.

Each stage consumes immutable upstream artifacts and emits a new artifact. A later stage must never mutate an upstream source or receipt.

## 3. Stage-specific cache keys

Cache keys are domain-separated and include the stage version plus all semantic inputs.

| Cache | Required key inputs | Reuse boundary |
|---|---|---|
| Commit/tree resolution | repository + immutable commit SHA + Git API/tree reader version | exact commit only |
| Tree traversal | root tree SHA + traversal version + API response contract | same tree and traversal version |
| Raw blob | repository + Git blob SHA + raw SHA-256 + object type | exact bytes only |
| Path classification | snapshot ID + path bytes + mode/type + classifier version | exact path entry |
| AST parse | raw SHA-256 + Python version + AST feature version + parser version + source encoding policy | exact bytes and parser runtime |
| Candidate discovery | parse artifact ID + detector set/version + scope resolver version | exact AST and detector grammar |
| Extractor result | candidate IDs + extractor grammar version + binding resolver version + schema version | all dependencies unchanged |
| Proof graph | extractor artifacts + proof rules/version + dependency graph version | exact proof inputs |
| Cross-file reconciliation | snapshot ID + all required extractor outputs + reconciliation version | complete matching source set |
| Report validation | report artifact hash + ledger schema version + validator version | exact report/schema |
| Report serialization | report model + serializer version + canonicalization version | D-06/JCS state must match |
| CI/test evidence | commit SHA + workflow file SHAs + command + runner image + dependency lock/environment identity | exact run context only |
| Database evidence | database target + catalog query-set version + schema snapshot identity + PostgreSQL version | same DB snapshot only |

A cache key must include a version for every parser, grammar, resolver, schema, policy and serializer that can alter output.

## 4. Cache isolation and poisoning controls

### 4.1 Namespace isolation

- Cache namespace includes repository identity.
- No cache entry may be read across repositories solely because blob bytes happen to match.
- Branch names are not cache namespaces; immutable commit/tree/object IDs are.
- PR/untrusted-branch jobs cannot write cache entries consumed by protected main jobs without re-verification.
- Local user cache directories are not trusted evidence stores.

### 4.2 Immutable content-addressed entries

- Cache entries are write-once by key.
- Existing key with different content SHA is a cache-integrity failure.
- Cache read recomputes content SHA before deserialization/use.
- Metadata records exact input key and producing tool versions.
- Partial/cancelled outputs are never promoted to complete cache entries.
- Cache eviction does not delete evidence artifacts or historical receipts.

### 4.3 Serialization safety

- Cache metadata uses a constrained, non-executable data format.
- Do not use Python pickle or arbitrary object deserialization.
- Do not import application modules to reconstruct cached objects.
- Reject unknown schema versions and unexpected fields.
- Do not execute cached code, loaders, lambdas or commands.
- Do not store secrets, learner rows, audio payloads or raw database data.

### 4.4 Symlink/path safety

- Cache storage paths are generated from validated IDs, not source-controlled filenames.
- Reject path traversal and symlink escape.
- Write to a temporary file inside the cache root, fsync where supported, then atomically replace.
- Re-check cache root ownership/permissions before use.
- A cache entry cannot overwrite a source file or repository path.

## 5. Deterministic replay contract

The same pinned inputs and versions must produce the same semantic ledger and deterministic report bytes.

### 5.1 Pinned execution inputs

Record:
- source commit and tree;
- exact path set and blob hashes;
- Python implementation and version;
- AST feature version;
- parser/detector/extractor/binding versions;
- report schema version;
- serializer/canonicalization version;
- OS/architecture where relevant;
- locale and timezone;
- text encoding policy;
- environment variables that affect parsing, excluding their secret values.

No network, database, provider, random or wall-clock dependency is permitted in the static parser.

### 5.2 Deterministic ordering

Use explicit sort keys:
- paths by raw Git path bytes;
- source spans by start byte offset then end byte offset;
- candidates by path ID, span, extractor ID and detector ID;
- records by record type and stable record ID;
- graph edges by edge type, from ID and to ID;
- findings by severity rank, finding code, primary claim and source locator.

Do not depend on:
- dictionary/set iteration order;
- filesystem traversal order;
- thread completion order;
- locale-specific string sorting;
- random UUIDs;
- timestamps;
- machine-local absolute paths.

### 5.3 Source locations

- Preserve raw source bytes.
- Store line/column for human review and byte offsets for stable source slicing.
- Python AST `col_offset`/end offsets are UTF-8 byte offsets, not Unicode code-point indices; the parser must not mix them.
- CRLF/LF changes alter raw blob identity even if parsed semantics are equivalent.
- Formatting-only changes may preserve semantic record keys but must change source artifact identity and locator receipt.

### 5.4 Time and environment separation

Acquisition timestamps, CI start times and reviewer timestamps belong in noncanonical receipts. They must not be included in deterministic semantic record identity.

The report may include a separate run receipt that records timestamps and environment. The deterministic report projection must exclude unstable runtime fields or mark them as noncanonical metadata.

### 5.5 Replay acceptance

- Run the same snapshot twice in fresh processes.
- Use different `PYTHONHASHSEED` values.
- Use different working directories.
- Verify deterministic semantic records and ordering.
- Verify identical report bytes only under the same serializer/canonicalization version.
- Preserve separate receipts for the two executions.
- Any difference must be explained by an explicitly noncanonical field; unexplained differences fail determinism.

## 6. Resource-budget parameter model

A parser is not bounded merely because it has a timeout. Every stage needs explicit, measured ceilings.

### 6.1 Required limits

| Parameter | Applies to | Required behavior when exceeded |
|---|---|---|
| max_tree_entries | Git tree traversal | stop and mark source snapshot PARTIAL |
| max_tree_depth | subtree traversal | stop affected subtree; no COMPLETE |
| max_source_files | manifest | mark scope PARTIAL |
| max_file_bytes | one blob | do not parse; record FILE_SIZE_LIMIT |
| max_total_source_bytes | all required source blobs | stop acquisition; PARTIAL |
| max_ast_nodes_per_file | one parsed file | stop candidate extraction for that file |
| max_ast_depth | nested syntax | reject/mark unsupported; no recursive crash |
| max_candidates_per_file | broad detector output | stop and report truncation |
| max_total_candidates | full snapshot | stop and mark report PARTIAL |
| max_binding_edges | proof graph | stop graph expansion and report limit |
| max_graph_nodes | evidence graph | stop and mark incomplete |
| max_graph_edges | evidence graph | stop and mark incomplete |
| max_diagnostics | errors/warnings | retain counts and bounded samples |
| max_report_bytes | serialized report | stop publication; never truncate silently |
| max_wall_time | whole run/stage | cancel safely and emit partial receipt |
| max_memory | whole process | process-level limit; no in-process promise |
| max_cache_bytes | cache | evict disposable entries only |
| max_concurrent_reads | blob fetch | bounded concurrency; deterministic result order |

### 6.2 Calibration method

Do not invent final production limits before the complete source tree is measured.

1. Acquire the full tree and classify required source files.
2. Measure file count, per-file bytes, total Python bytes, AST node count/depth, candidate count, graph size and output size.
3. Run on the lowest supported CI runner with memory/time profiling.
4. Set limits above the measured baseline with explicit headroom.
5. Keep a hard ceiling independent of the measured baseline.
6. Test just-below, exact-boundary and just-above values.
7. Recalibrate only when the source snapshot or parser version materially changes.
8. Store the measurement artifact and approval for each limit set.

The existing 20,000-AST-node limit in a separate learner-code static analyzer must not be copied automatically into PR0; its workload and grammar differ.

### 6.3 Process isolation

- File-size checks occur before AST parse.
- AST parsing and traversal run in a bounded process, not an unbounded application server request.
- A process-level memory limit is required; Python exception handling is not a memory boundary.
- A hard timeout must terminate the parser process, not merely abandon a thread.
- No subprocess may execute application code or imported handlers.
- Worker count and file read concurrency are bounded.
- A timeout or memory kill creates an explicit partial artifact and reason code.

## 7. Checkpoints and recovery

Checkpoint after:
1. source snapshot;
2. tree traversal;
3. path classification;
4. blob fetch/hash;
5. AST parse;
6. candidate discovery;
7. each extractor group;
8. proof graph;
9. reconciliation;
10. validation;
11. serialization.

Checkpoint rules:
- checkpoint is immutable and keyed by exact stage inputs;
- stage restart verifies checkpoint hash before reuse;
- incomplete stage is not treated as completed;
- cancellation does not delete earlier valid artifacts;
- resumed run creates a new receipt linked to the previous run;
- changed inputs invalidate dependent checkpoints;
- checkpoint files are stored outside the repository source tree;
- no partial checkpoint is published as a final complete report.

### 7.1 Failure codes

Suggested bounded reason codes:
- TREE_LIMIT;
- TREE_TRUNCATED;
- FILE_SIZE_LIMIT;
- TOTAL_BYTES_LIMIT;
- AST_NODE_LIMIT;
- AST_DEPTH_LIMIT;
- CANDIDATE_LIMIT;
- GRAPH_NODE_LIMIT;
- GRAPH_EDGE_LIMIT;
- REPORT_SIZE_LIMIT;
- WALL_TIME_LIMIT;
- MEMORY_LIMIT;
- CACHE_HASH_MISMATCH;
- CACHE_SCHEMA_UNSUPPORTED;
- CHECKPOINT_INPUT_MISMATCH;
- SOURCE_CHANGED_DURING_ACQUISITION;
- CANCELLED_BY_OPERATOR.

Every code includes source/stage locator and whether the result is PARTIAL or FAILED.

## 8. Cache invalidation matrix

| Change | Cache layers invalidated |
|---|---|
| New commit, same tree | commit receipt, commit-bound CI; tree/blob/AST may be reused |
| New tree, unchanged blob | snapshot/path mapping; raw blob may be reused |
| Raw blob changed | blob, AST, candidates, extractors, proof graph, report |
| Parser version changed | AST and all downstream stages |
| Detector version changed | candidates and all downstream stages |
| Extractor grammar changed | affected extractor outputs, proof graph, reconciliation and report |
| Binding resolver changed | binding proofs, derived records, graph and report |
| Ledger schema changed | validation/serialization; semantic records only if schema meaning changes |
| JCS/canonicalization changed | canonical report digest and deterministic serialization |
| CI workflow changed | CI trust/test receipts |
| Package/lockfile changed | dependency and runtime test receipts |
| SQL migration changed | migration replay, schema/RLS/RPC claims and dependent gates |
| Live DB schema changed | DB snapshot, RLS/ACL/RPC claims and DB gates |
| External database target changed | all live DB evidence |
| Evidence policy/decision changed | affected claim/gate evaluation; source artifacts remain intact |

## 9. Replay and resource test vectors

| ID | Scenario | Expected |
|---|---|---|
| CACHE001 | Same blob, same parser version, two runs | AST cache hit after SHA recheck |
| CACHE002 | Same blob, parser version changed | AST cache miss |
| CACHE003 | Same tree, new commit metadata | source AST may reuse; commit-bound CI does not |
| CACHE004 | Same key but altered cache bytes | CACHE_HASH_MISMATCH; stop |
| CACHE005 | Untrusted PR attempts to populate protected cache | reject or isolate namespace |
| CACHE006 | Cache metadata contains unknown schema version | reject |
| CACHE007 | Cache contains pickle/object payload | reject |
| CACHE008 | Cache path is symlink outside root | reject |
| REP001 | Different PYTHONHASHSEED | same semantic ledger |
| REP002 | Different working directory | same semantic ledger; no absolute paths |
| REP003 | CRLF versus LF | distinct raw source artifact |
| REP004 | Unicode Bengali text in source | byte offsets and text extraction remain consistent |
| REP005 | Same inputs, changed timestamps | deterministic report projection unchanged |
| RES001 | File just below max_file_bytes | parse allowed |
| RES002 | File exactly at max_file_bytes | defined boundary behavior |
| RES003 | File above max_file_bytes | FILE_SIZE_LIMIT and PARTIAL |
| RES004 | AST depth above configured cap | bounded failure, no crash/hang |
| RES005 | Candidate count exceeds cap | explicit truncation finding |
| RES006 | Graph edge cap reached | graph incomplete; gates PARTIAL |
| RES007 | Process exceeds wall time | process terminated; checkpoint recovery possible |
| RES008 | Process exceeds memory limit | process terminated; no false COMPLETE |
| RES009 | Report exceeds output cap | no silent truncation or publication |
| RES010 | Cancel during blob acquisition | prior verified artifacts preserved; run PARTIAL |

These vectors are specifications only; no tests were created or run.

## 10. Findings

- CACHE001 — every cache requires stage-specific keys with all semantic input versions.
- CACHE002 — cache content must be immutable, re-hashed on read and isolated across repositories/trust domains.
- REP001 — timestamps and environment metadata must be separated from deterministic report content.
- REP002 — Python AST byte offsets must not be confused with Unicode character indices.
- RES001 — numeric limits must be calibrated from the complete source baseline and measured CI runner.
- RES002 — parser limits need process-level memory/time isolation, not thread timeouts alone.
- REC001 — checkpoints must be immutable, input-bound and recoverable without promoting partial work.
- No cache, parser, tests, dependencies, source, CI, database, merge or deployment changes.

## 11. Next batch

**Batch 328 — PR0 Static Parser Isolation Boundary, Threat Model and CI Execution Policy.**

- Define parser process permissions, filesystem boundaries and forbidden capabilities.
- Specify how to prove the parser never imports or executes application modules.
- Define CI trigger, token permissions, fork/PR trust and cache isolation rules.
- Define artifact publication, retention and secret-scanning gates.
- Documentation-only; no parser, tests, workflow, dependency, source, database, merge or deployment changes.
