# PR0 Import Event Caller Attribution, Test Discovery Path Mutations and Runtime Receipt Integrity — Batch 355

**Document ID:** MINDLOOM-ARCH-360  
**Research batch:** 355  
**Status:** IN_RESEARCH / DRAFT — source and interpreter semantics audited; no runtime probe or workflow change  
**Pinned repository baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Python source reference:** CPython v3.12.16  
**Parent:** Documents 351–354 and supplementary runtime-import contracts

---

## 1. Executive result

This batch closes three design gaps left by the earlier runtime-import receipt work:

1. **Caller attribution:** CPython's import audit event carries the requested module name and search-path/finder state, but no caller frame or source location. A bounded best-effort frame snapshot can be added, but it has side effects and must be explicitly classified as supplemental evidence.
2. **Test discovery path state:** the current workflow's unittest discovery changes the import search path. CPython 3.12.16 inserts the absolute tests directory into sys.path when it is not already present. The benchmark support module also performs an unconditional repository-root insertion on every module execution. These facts affect import identity and must be represented in the receipt.
3. **Receipt integrity:** event sequence, buffer overflow, concurrent imports, hook installation, module snapshots and process provenance need independent validation. A Python-level audit hook is telemetry, not a tamper-proof security control.

A fresh source read corrects Batch 352: scripts/audit_engine_dependencies.py conditionally inserts the repository root; tests/subject_topic_benchmark.py unconditionally inserts it at line 20. The latter can run once for each distinct module identity. The runtime effect remains unconfirmed until a read-only runtime receipt is collected.

No runtime probe, audit hook, test, parser, workflow, source or dependency was changed or executed in this batch.

## 2. Exact CPython import-event contract

### 2.1 Event arguments

The Python 3.12 audit-event table defines the import event arguments as:
- module;
- filename;
- sys.path;
- sys.meta_path;
- sys.path_hooks.

The pinned CPython 3.12.16 C implementation calls the event from import_find_and_load with the absolute module name, None for filename, and the current path/finder/hook objects. The C import path checks sys.modules first; normal cache hits bypass import_find_and_load and emit no import audit event.

Therefore:
- the event does not identify the Python caller;
- filename is not a resolved source path;
- sys.path is event-time search state, not a path-mutation event;
- module is the requested absolute name, not proof that a spec resolved or execution completed;
- event absence cannot establish that no import statement/call occurred.

Official references:
- https://docs.python.org/3.12/library/audit_events.html
- https://docs.python.org/3.12/library/sys.html#sys.addaudithook
- https://github.com/python/cpython/blob/v3.12.16/Python/import.c
- https://peps.python.org/pep-0578/

### 2.2 Import mechanism coverage inherited from Batch 354

| Mechanism | Audit event coverage | Receipt interpretation |
|---|---|---|
| import statement / builtins.__import__ | cache-miss path only | observed cache-miss attempt |
| normal sys.modules cache hit | no event | cannot infer a call from cache presence |
| importlib.import_module | does not traverse the C import audit-event path in inspected CPython | source-declared API call; no audit event expected |
| importlib.util.find_spec | no import event | finder/discoverability query, not import |
| importlib.reload | no complete import-request event | reload path outside complete event coverage |
| direct spec/loader execution | no standard C import event guaranteed | separate loader evidence required |
| direct sys.modules mutation | no import event | cache mutation, separate source/runtime evidence |

Do not broaden the meaning of an audit event to cover these mechanisms.

## 3. Caller attribution: evidence levels

### 3.1 No caller field exists in the event

The import event arguments contain no frame, filename-resolved origin, line, function or callsite ID. A caller cannot be extracted from event arguments alone.

The target module name can later be joined to a module-cache snapshot by exact key. If a module is present, its __spec__.origin may identify the loaded origin. A failed request may have no module object or origin; loader/discovery error evidence is needed. Never substitute the event's filename argument, which is None in the inspected C implementation.

### 3.2 Optional bounded frame capture

A future isolated telemetry subprocess may capture a small frame summary while handling the import event:

- call sys._getframe only when caller attribution is enabled;
- use a per-thread reentrancy guard before frame inspection;
- walk a bounded number of frames;
- skip the audit callback and known frozen/importlib bootstrap frames;
- retain only safe primitives: normalized filename, code qualified name, line number, bytecode offset and optional source-position tuple;
- stop at the first repository frame and optionally retain a short bounded caller chain;
- never retain frame objects after extraction;
- never inspect frame locals, globals, arguments, closures or arbitrary object reprs;
- discard absolute paths outside the approved roots or replace them with an opaque path digest;
- classify C-only/no-Python-frame callers explicitly;
- if any step fails, record CALLER_UNAVAILABLE and continue the audit callback without raising.

Python documents that sys._getframe raises its own sys._getframe audit event and is a CPython implementation detail. The reentrancy guard must therefore ignore nested frame-inspection events while the outer import callback is extracting attribution. See https://docs.python.org/3.12/library/sys.html#sys._getframe.

### 3.3 Why frame capture is not authoritative

Frame capture can be absent or ambiguous:
- the import may originate in C code with no useful Python caller frame;
- the top Python frame may be importlib/unittest machinery rather than the application callsite;
- several import expressions may share one source line;
- bytecode/source position mapping can be unavailable or differ by runtime build;
- tracing/debugger state can affect observation;
- sys._getframe itself generates an audit event and can be affected by other hooks.

Therefore caller attribution states are:

| State | Meaning |
|---|---|
| CALLER_EXACT_SOURCE_SPAN | frame position maps uniquely to one pinned AST import callsite |
| CALLER_SOURCE_LINE_ONLY | repository path/function/line maps, but multiple calls share the line |
| CALLER_RUNTIME_FRAME_ONLY | a safe Python frame exists but no static source mapping is available |
| CALLER_IMPORTLIB_OR_TEST_LOADER | the observed caller is interpreter/test-loader machinery |
| CALLER_C_OR_NATIVE | no useful Python caller frame exists |
| CALLER_UNAVAILABLE | frame capture failed or was disabled |
| CALLER_AMBIGUOUS | multiple source callsites remain possible |

No caller state is inferred from module-name similarity.

### 3.4 Static callsite join

A runtime frame may be joined to the static import-callsite inventory only by:
- exact pinned source blob/path;
- qualified code/function identity where available;
- line and optional column/bytecode position;
- compatible Python runtime/build;
- unique matching AST callsite.

If multiple AST callsites remain, preserve all candidate IDs and mark ambiguity. Do not choose the nearest line or first matching name.

For unittest discovery imports, the caller is normally TestLoader._get_module_from_name, not the test module being imported. The event's module name identifies the target test module; it does not identify a source caller inside that module, which has not executed yet.

## 4. Audit-hook callback and reentrancy contract

### 4.1 Hook installation

The hook is installed only in a dedicated subprocess and before test discovery begins. After calling sys.addaudithook:
1. emit a private, non-secret sentinel event;
2. verify that the receipt hook observed the sentinel;
3. record the exact Python runtime/build and hook configuration;
4. if the sentinel is absent, mark AUDIT_HOOK_NOT_CONFIRMED;
5. do not claim event completeness.

Python documents that an existing hook raising RuntimeError can prevent a new Python hook from being added while suppressing the exception. Successful return from sys.addaudithook is therefore not sufficient proof of installation. See https://docs.python.org/3.12/library/sys.html#sys.addaudithook.

### 4.2 Reentrancy

If optional caller capture invokes sys._getframe, that operation raises a nested sys._getframe audit event. The callback must:
- set a thread-local guard before frame inspection;
- immediately ignore nested events while the guard is set;
- clear the guard in a finally-equivalent path;
- never recurse into importlib, inspect, traceback formatting or any helper that imports modules;
- never let a nested telemetry failure abort the import.

The nested sys._getframe event is not an import event and must not be counted as one.

### 4.3 Bounded callback behavior

- no blocking file/network/database I/O;
- no mutation of sys.modules, sys.path, sys.meta_path or sys.path_hooks;
- no module import from the callback;
- no event object/frame retention;
- bounded frame depth and event size;
- bounded in-memory buffer;
- callback exceptions are caught and counted as telemetry errors;
- overflow or callback failure makes the receipt PARTIAL;
- no dropped event is silently represented as zero events.

Frame capture should be an optional diagnostic mode. The default low-intrusion audit stream can remain event-argument-only.

## 5. Test discovery path mutation: exact source behavior

### 5.1 Interpreter startup path

Python 3.12 documents:
- python -m module prepends the current working directory to sys.path;
- python script.py prepends the script directory;
- python -c prepends an empty string representing the current working directory.

See https://docs.python.org/3.12/library/sys.html#sys.path.

The current core workflow runs from the repository checkout and invokes:

    python -m unittest discover -s tests -v

The initial interpreter path therefore includes the repository working directory before unittest discovery changes it.

### 5.2 CPython 3.12.16 TestLoader.discover behavior

The pinned source v3.12.16/Lib/unittest/loader.py establishes:
1. if top_level_dir is omitted and no prior loader top-level directory exists, it sets top_level_dir = start_dir;
2. it converts top_level_dir to an absolute path;
3. if that path is not already in sys.path, it inserts it at index 0;
4. for a directory start_dir equal to top_level_dir, the ordinary directory-discovery branch does not remove that inserted path;
5. test paths are sorted before import;
6. module names are derived relative to top_level_dir;
7. _get_module_from_name imports each discovered module by name.

For the current command, start_dir is tests and top_level_dir defaults to tests. The tests directory is inserted at the front of sys.path if absent. Since start_dir is a directory equal to top_level_dir, the special removal branch used for dotted-module discovery is not taken. The tests directory therefore remains in sys.path after discovery.

Source:
- https://raw.githubusercontent.com/python/cpython/v3.12.16/Lib/unittest/loader.py
- https://docs.python.org/3.12/library/unittest.html#test-discovery

This is a static source fact about the pinned interpreter implementation; no runtime probe was performed.

### 5.3 Current test-module naming consequences

With start_dir and top_level_dir both set to tests:
- test modules are imported as top-level names such as test_learning_benchmark;
- tests/ is placed on sys.path for bare module imports;
- the repository root remains available from python -m startup;
- package-qualified imports such as tests.subject_topic_benchmark can also resolve from the repository root.

This permits one physical source file to be loaded under distinct module names if different test modules use bare and package-qualified imports.

### 5.4 Confirmed source-level alias candidate

Pinned source references:
- tests/test_learning_benchmark.py imports tests.subject_topic_benchmark;
- tests/test_subject_topic_quality.py imports tests.subject_topic_benchmark;
- tests/test_subject_topic_benchmark.py imports subject_topic_benchmark;
- both names resolve to the physical source tests/subject_topic_benchmark.py under the current discovery path assumptions.

The module's line 20 performs an unconditional sys.path.insert(0, repository_root) on each module execution. If both module names are loaded in one process, the file can execute twice and insert duplicate repository-root entries. The actual two-module-object outcome remains runtime-unverified until a same-process sys.modules snapshot is collected.

### 5.5 Other path mutation site

scripts/audit_engine_dependencies.py has a conditional repository-root insertion:
- when executed as python scripts/audit_engine_dependencies.py, Python initially prepends scripts/; the root may then be inserted at index 0;
- when imported by the unittest process launched with python -m, the repository root is already present, so the conditional insertion is normally a no-op.

Do not merge this behavior with the unconditional benchmark-module insertion. They are distinct path-mutation rules and invocation contexts.

### 5.6 Default pattern distinction

The current workflow's command uses unittest's default pattern test*.py. This includes test-prefixed modules but not tests/subject_topic_benchmark.py, which is a support module imported by tests. Keep these source roles distinct:
- discovered test module;
- imported support module;
- benchmark script invoked directly;
- test helper or fixture module.

Do not count a support module as a discovered test merely because it is imported by a test.

## 6. Path-state receipt model

Capture ordered path-state snapshots at:
- PROCESS_START (before receipt hook installation, where practical);
- BEFORE_DISCOVERY;
- AFTER_DISCOVERY;
- BEFORE_EXECUTION;
- AFTER_EXECUTION;
- BEFORE_RECEIPT_SERIALIZATION.

Each snapshot records:
- snapshot ID and phase;
- process and invocation identity;
- ordered sys.path entries, preserving duplicates;
- normalized path class: repository-relative, tests-root, scripts-root, stdlib, site-packages, external or opaque;
- duplicate occurrence index;
- digest of the ordered normalized path list;
- sys.meta_path qualified type list;
- sys.path_hooks qualified type list;
- sys.path_importer_cache key summary;
- sys.modules snapshot reference/digest.

Never sort sys.path: order affects import resolution. Never deduplicate entries: repeated root insertion is part of the evidence. Never store arbitrary finder reprs or full private environment paths.

### 6.1 Path transition model

A transition includes:
- before_snapshot_id;
- after_snapshot_id;
- ordered added entries;
- ordered removed entries;
- entries whose multiplicity changed;
- expected framework operation, if explicitly known;
- static mutation candidate IDs;
- attribution status.

Path transition classifications:
- TESTLOADER_TOP_LEVEL_INSERTION_OBSERVED;
- PATH_DELTA_OBSERVED;
- DUPLICATE_PATH_ENTRY_OBSERVED;
- STATIC_MUTATION_CANDIDATE_ONLY;
- PATH_MUTATION_ATTRIBUTION_AMBIGUOUS;
- PATH_STATE_UNCHANGED.

There is no standard sys.path.insert audit event. A difference between snapshots proves only that the path list changed between those phases. It does not prove which source line performed the mutation. Static candidate links must remain candidates unless a separate exact runtime mechanism establishes attribution.

### 6.2 Event-time path digest

For each import audit event:
- snapshot the ordered sys.path values immediately;
- preserve duplicate entries;
- normalize approved repository paths to repository-relative forms;
- classify standard-library/site-packages roots without leaking user-specific paths;
- hash the ordered normalized list;
- record sys.meta_path/sys.path_hooks type digests;
- do not retain mutable list references for later serialization.

This gives the import search state observed at the cache-miss event. It does not record the exact mutation event that created the state.

## 7. Runtime import receipt schema additions

Each event extends the Batch 353 RuntimeImportEvent with:

| Field | Meaning |
|---|---|
| event_sequence | Unique process-local monotonically assigned integer |
| monotonic_timestamp_ns | Ordering/timing coordinate, not wall-clock time |
| process_token | Receipt-local process identity |
| thread_token | Receipt-local thread identity |
| import_event_name | Exact CPython audit event name |
| requested_module_name | Event argument module name |
| filename_argument_state | NONE or other observed safe state |
| sys_path_snapshot_digest | Ordered path state at event time |
| meta_path_type_digest | Safe finder type projection |
| path_hooks_type_digest | Safe hook type projection |
| caller_attribution_state | CALLER_* enum from Section 3 |
| caller_frame_summary | Bounded safe frame primitives only |
| static_callsite_candidate_ids | Zero or more exact source candidates |
| discovery_target_module_id | Target test module, when in discovery phase |
| capture_phase | BEFORE_DISCOVERY, DISCOVERY, EXECUTION or other named phase |
| callback_error_state | NONE or opaque telemetry failure code |

The event target's resolved origin is a separate post-event relationship, joined through a later module snapshot or loader error record. Do not store the event filename argument as the resolved origin.

## 8. Receipt integrity and trust levels

### 8.1 Integrity dimensions

Keep these separate:
- **Structure:** receipt conforms to pinned schema and bounded count/size limits.
- **Sequence:** event sequence IDs are unique and ordered; gaps reconcile with explicit dropped-event counters.
- **Content:** event, path snapshot and module snapshot digests recompute.
- **Process binding:** receipt identifies child process, invocation, exit code and parent-observed output digest.
- **Workflow binding:** receipt binds commit/tree/workflow/run/job/attempt/runtime.
- **Authenticity:** a trusted signer/attestation authenticates who produced the receipt, if implemented.

A SHA-256 digest detects changed bytes only when the expected digest is trusted. It does not authenticate the producer.

### 8.2 Event ordering and concurrency

- Sequence numbers are assigned inside a short critical section or an equivalent thread-safe mechanism.
- Each event records a monotonic timestamp and receipt-local thread token.
- Do not rely on wall-clock timestamps for ordering.
- Multiple threads may interleave import events; preserve observed sequence rather than sorting by module name.
- If sequence assignment, buffer append or callback capture fails, increment a bounded telemetry-error/drop counter.
- Event buffer capacity is fixed by configuration and included in the receipt contract.
- If capacity is exceeded, receipt status is PARTIAL and dropped count is explicit.
- No unbounded list, synchronous file write or blocking network operation is allowed inside the audit hook.

### 8.3 Hashes and digests

- Canonicalize the event list after the subprocess exits.
- Compute an event-stream digest over the ordered event projection.
- Compute separate digests for path snapshots, module snapshots, discovery receipt and execution receipt.
- Bind all child artifacts to commit/tree, test-source-set digest, harness build, Python runtime and invocation identity.
- Keep timestamps, duration and runner metadata outside stable semantic event/result digests.
- Parent recomputes all child-provided digests and validates the event sequence, path transitions and module aliases.

### 8.4 Integrity limitations

The Python-level hook executes inside the same process as test code. It is not a security boundary and cannot prove that untrusted test code did not manipulate sys.modules, disable/avoid an observation path, or falsify its own output. The receipt is diagnostic evidence about one invocation, not a tamper-proof attestation.

A future authenticated receipt would require a separately reviewed trusted runner/signer boundary. Do not claim signature, SLSA level or security-grade import monitoring in PR0 v1.

## 9. Test vectors and expected outcomes

| ID | Scenario | Expected receipt behavior |
|---|---|---|
| CA01 | Uncached import statement from repository function | cache-miss event; best-effort caller frame |
| CA02 | Same module imported again from cache | no second import event; no inferred call count |
| CA03 | importlib.import_module on uncached module | no C import audit event; source edge remains static evidence |
| CA04 | find_spec on unloaded module | no import event; classify discoverability probe |
| CA05 | import originates in C extension | caller state CALLER_C_OR_NATIVE |
| CA06 | two import statements on same line | source-line-only or ambiguous unless bytecode mapping uniquely proves one |
| CA07 | caller frame is importlib bootstrap | classify runtime machinery; do not attribute to target module |
| CA08 | sys._getframe invoked by hook | nested event ignored under reentrancy guard; outer import event retained |
| CA09 | frame capture raises or is unavailable | CALLER_UNAVAILABLE; import event still recorded |
| CA10 | audit hook installation suppressed by prior RuntimeError hook | sentinel missing; AUDIT_HOOK_NOT_CONFIRMED |
| CA11 | test loader imports a test module | caller is unittest loader; target module name is separate |
| CA12 | TestLoader.discover with start_dir=tests and implicit top-level | tests path inserted and remains in sys.path for directory discovery |
| CA13 | tests/subject_topic_benchmark imported package-qualified | benchmark source executes; unconditional root insertion candidate |
| CA14 | same file imported bare after package-qualified | two module names; duplicate path insertion candidate; runtime object identity must be snapshotted |
| CA15 | benchmark module imported twice under distinct names | two sys.modules keys/origin match; distinct object tokens only if runtime proves |
| CA16 | dependency-audit script executed as a script | conditional root insertion may occur |
| CA17 | dependency-audit module imported when root already present | conditional insertion normally no-op |
| CA18 | audit event buffer reaches capacity | PARTIAL with exact dropped/overflow count |
| CA19 | two threads emit cache-miss events concurrently | unique ordered sequence; thread tokens preserved |
| CA20 | child emits valid-looking but altered digest | parent recomputation rejects |
| CA21 | child exit is nonzero after writing receipt | process status overrides child COMPLETE claim |
| CA22 | original CLI and instrumented loader wrapper produce different test IDs | wrapper not accepted as equivalent |
| CA23 | support module imported but not discovered as test | support-module role, not test count |
| CA24 | path list contains repeated repository root | duplicates preserved in ordered snapshot |

These are future acceptance vectors. No runtime probe or test was run.

## 10. Invocation-equivalence protocol

If the runtime receipt requires an explicit Python wrapper around TestLoader:
1. preserve the current start directory, pattern, top-level directory, working directory, environment and Python runtime;
2. use one TestLoader discovery call only;
3. do not perform a second discovery solely for telemetry;
4. capture BEFORE_DISCOVERY and AFTER_DISCOVERY snapshots;
5. preserve the same sorted discovery order;
6. compare fully qualified discovered test IDs, loader errors and count against the current CLI invocation in separate clean subprocesses;
7. compare final outcomes only if both executions are approved and safe to run;
8. reject the wrapper as equivalent if module names, order, path state or test IDs differ unexpectedly.

The wrapper must not silently switch to package-qualified discovery or add a different top-level directory. Such a change is an import-mode migration, not a telemetry-only wrapper.

## 11. Corrective source findings

- **CALL001:** import audit event has no caller frame/source location.
- **CALL002:** caller frame capture via sys._getframe emits a nested audit event and requires a reentrancy guard.
- **CALL003:** C/native imports may have no useful Python caller frame.
- **CALL004:** unittest loader is the caller for discovery-time module imports; target test module is not the caller.
- **PATH001:** TestLoader.discover inserts the absolute top-level directory into sys.path when absent.
- **PATH002:** for the current directory-based start_dir=tests case, the inserted path is not removed by the ordinary directory branch.
- **PATH003:** tests/subject_topic_benchmark.py line 20 inserts repository root unconditionally.
- **PATH004:** scripts/audit_engine_dependencies.py root insertion is conditional and depends on invocation context.
- **PATH005:** sys.path mutations do not produce a standard dedicated audit event.
- **PATH006:** path snapshot differences prove phase-level change, not exact mutating source line.
- **PATH007:** ordered duplicate path entries must be preserved because path order affects import resolution.
- **RINT001:** sys._getframe caller capture must not retain frames or locals.
- **RINT002:** event buffer overflow/callback errors force PARTIAL.
- **RINT003:** sequence uniqueness and drop reconciliation are mandatory.
- **RINT004:** receipt digest does not authenticate the child process or its claims.
- **RINT005:** child exit code and parent-observed artifact digest must be checked independently.
- **RINT006:** no runtime alias is confirmed without same-process sys.modules object-identity evidence.

## 12. Required acceptance gates

- [ ] CPython 3.12.16 audit-event argument behavior matches the receipt schema.
- [ ] Cache-hit/importlib/find_spec blind spots remain explicit.
- [ ] Caller capture is optional, bounded, redacted and reentrancy-safe.
- [ ] Nested sys._getframe events cannot recurse or abort import.
- [ ] No frame/local/global objects survive in the receipt.
- [ ] Import target origin is resolved from later module/loader evidence, not event filename.
- [ ] TestLoader discovery path insertion is recorded with exact phase and order.
- [ ] Benchmark module unconditional path insertion is distinguished from the conditional dependency-audit insertion.
- [ ] Bare/package-qualified module aliases are reported as candidates until runtime snapshots prove object identity.
- [ ] Duplicate sys.path entries are preserved, not deduplicated.
- [ ] Test support modules are not counted as discovered test cases.
- [ ] Instrumented wrapper is compared against original CLI test IDs and outcomes.
- [ ] Event sequence, buffer overflow, thread interleaving and digest checks pass.
- [ ] Parent rejects child receipt digest/status mismatch.
- [ ] Receipt is described as diagnostic telemetry, not security attestation.

## 13. Status and authorization

- CPython 3.12.16 audit-event arguments and unittest loader path behavior were inspected from pinned official documentation/source.
- Current MindLoom path-mutation source sites and import-name variants were re-fetched from pinned main.
- Batch 352's conditional/unconditional path-mutation description was corrected in its source document.
- Runtime caller attribution, sys.path transitions, duplicate module object identity and receipt emission remain NOT EXECUTED.
- No audit hook, runtime probe, tests, parser, workflow, dependency, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 14. Next batch

**Batch 356 — PR0 Runtime Import Receipt End-to-End Verification and Test-Discovery Parity Plan.**

- Define a controlled same-process experiment for caller attribution, event-time search path, module origin and path transitions.
- Compare original unittest CLI behavior with the proposed receipt wrapper without changing test import identities.
- Specify expected evidence for the benchmark module alias and repeated sys.path insertion.
- Define independent parent-side receipt verification and residual trust limitations.
- Documentation-only; no audit hook, runtime probe, tests, parser, workflow, source or dependency changes.
