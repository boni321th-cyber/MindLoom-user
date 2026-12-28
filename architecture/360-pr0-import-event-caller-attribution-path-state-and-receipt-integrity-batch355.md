# PR0 Import Event Caller Attribution, Test Discovery Path Mutations and Runtime Receipt Integrity — Batch 355

**Document ID:** MINDLOOM-ARCH-360  
**Research batch:** 355  
**Status:** IN_RESEARCH / DRAFT — caller/path/receipt integrity contract; no runtime probe installed  
**Pinned baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 350–359

---

## 1. Executive result

A cache-miss audit event contains the requested module name and import search state, but its filename argument is `None`. To link an observed cache-miss request to a source edge, the runtime receipt needs bounded caller-frame metadata.

For MindLoom, event-time `sys.path` ordering is also material because:
- `scripts/audit_engine_dependencies.py` conditionally inserts the repository root at index 0 during module import;
- `tests/subject_topic_benchmark.py` has a second conditional root insertion;
- the test discovery root and repository root can both be present, enabling bare and package-qualified helper imports.

This batch defines safe caller attribution, path-state capture, event ordering and digest rules. It does not install an audit hook or execute a runtime probe.

## 2. Caller attribution from the audit callback

### 2.1 Why caller frames are needed

CPython 3.12/3.13's `import` audit event supplies `None` for filename. It does not directly identify:
- the Python source file that issued the import;
- the source line;
- the enclosing function or class;
- whether the import came from application code, a test, an external dependency or a C extension.

A bounded frame snapshot can provide candidate caller evidence without importing or executing any additional module.

### 2.2 CallerFrame schema

| Field | Meaning |
|---|---|
| `frame_depth` | Depth relative to audit callback |
| `module_name` | `frame.f_globals.get("__name__")` |
| `code_name` | `frame.f_code.co_name` |
| `code_qualname` | `co_qualname` when available |
| `filename_raw` | `frame.f_code.co_filename` |
| `filename_canonical` | Canonical source path when safely resolvable |
| `line_number` | `frame.f_lineno` |
| `first_line_number` | `frame.f_code.co_firstlineno` |
| `frame_role` | IMPORTLIB_INTERNAL, REPOSITORY_SOURCE, TEST_SOURCE, EXTERNAL_PACKAGE, C_EXTENSION_BOUNDARY, UNKNOWN |
| `source_tree_match` | exact pinned path/blob match state |

Do not inspect `f_locals`, argument values, global dictionaries or arbitrary objects. They may contain learner content, credentials, provider keys or other private data.

### 2.3 Bounded stack policy

Recommended:
- obtain the current frame using `sys._getframe` inside the audit callback;
- walk at most a small fixed depth (proposed maximum 8);
- record metadata only;
- retain importlib bootstrap frames instead of discarding them, but identify them as IMPORTLIB_INTERNAL;
- select the nearest non-importlib frame as a caller candidate only when unambiguous;
- if the import originates in C or no source frame exists, record NO_PYTHON_CALLER;
- if the source frame does not match the pinned tree, classify it EXTERNAL_OR_GENERATED.

`sys._getframe` raises an audit event of its own. The import receipt hook must ignore unrelated events and must not recursively log its own introspection activity.

The probe must handle `ValueError`, `AttributeError` and unavailable frame metadata without raising from the audit hook.

Official reference:
- [Python 3.12 sys._getframe](https://docs.python.org/3.12/library/sys.html#sys._getframe)

## 3. Static source-edge matching

A cache-miss event can be matched to a source edge using a three-part key:

`(caller_source_path, caller_line_number, requested_module_name)`

Matching priority:
1. exact caller path + line + literal target;
2. exact caller path + line + bounded dynamic target set;
3. exact caller path + target name where line spans are unavailable;
4. target name only, marked AMBIGUOUS if more than one source edge can issue it;
5. no match → EXTERNAL_OR_UNKNOWN.

For a multi-line import statement, use the AST node's full source span and accept the runtime line only when it falls within that span. Do not rewrite source or infer an import from nearby text.

For dynamic GlobalCore import:
- caller should be `src/engines/global_core.py`, line 61;
- requested module name should be a member of the literal 25-target map;
- if the module was already cached, no audit event is expected; a module snapshot may still show it.

## 4. Event-time sys.path capture

### 4.1 Required fields

For each cache-miss audit event:
- `sys_path_order_digest`;
- sanitized ordered `sys_path_entries`;
- `meta_path_finder_types`;
- `path_hook_callable_types`;
- `working_directory` classification;
- `python_safe_path_mode` if available;
- `path_state_snapshot_id`.

Preserve order. Do not sort `sys.path`, because order determines resolution precedence.

### 4.2 Sanitization

Each path entry is classified:
- REPOSITORY_ROOT;
- TESTS_DIRECTORY;
- SITE_PACKAGES;
- STANDARD_LIBRARY;
- EMPTY_CWD_ENTRY;
- EXTERNAL_ABSOLUTE;
- ZIP_ARCHIVE;
- NON_FILESYSTEM;
- UNKNOWN.

For external absolute paths:
- retain a stable salted/hash representation or approved path prefix;
- do not store home-directory usernames or arbitrary environment paths in a public artifact;
- preserve enough normalized information to detect order changes.

### 4.3 Path mutation causal timeline

Expected source behavior:
1. unittest discovery adds its configured top-level/start directory to the search path;
2. importing `tests.test_engine_dependency_audit` imports `scripts.audit_engine_dependencies`;
3. that module may insert the absolute repository root at index 0;
4. later package-qualified imports resolve from the root;
5. bare benchmark helper imports may resolve from the tests directory;
6. importing `tests.subject_topic_benchmark` executes the module's own root-insertion check, which may be a no-op if the root is already present.

The audit event for a module import occurs before that module's body executes. Therefore:
- the event for importing `scripts.audit_engine_dependencies` captures the pre-insertion path;
- an AFTER_MODULE/AFTER_DISCOVERY snapshot is needed to observe the new root entry;
- subsequent cache-miss events capture the modified path order;
- a cache-hit import produces no audit event and must not be inferred from a missing event.

## 5. Event ordering and thread safety

### 5.1 Event ordering

Each recorded event includes:
- monotonically increasing receipt-local sequence number;
- monotonic timestamp;
- thread token;
- process token;
- capture phase.

The sequence number is the primary receipt order. Timestamps are supporting evidence because multiple threads can emit events close together.

### 5.2 Buffer policy

The hook callback must:
- append a compact event record only;
- perform no file/network/database I/O;
- avoid importing helper modules;
- avoid arbitrary repr/str calls;
- use a bounded buffer;
- maintain an explicit dropped/overflow counter;
- set `receipt_complete=false` on overflow;
- never silently drop an event and still claim completeness.

A thread-safe append strategy must be selected for the actual CPython build. Do not rely on undocumented GIL atomicity as a cross-version guarantee. A lock must be initialized before hook installation; the callback must never invoke import-producing code while holding it.

### 5.3 Reentrancy

- The hook ignores non-import events except its own sentinel.
- A thread-local reentrancy guard prevents recursive recording.
- If the guard detects nested callback entry, increment a bounded recursion counter and return.
- No exception may escape the hook callback.
- If a callback failure occurs, record a telemetry error and mark the receipt PARTIAL.

## 6. sys.modules cache-state interpretation

At a cache-miss audit event, the C import path has already found the requested name absent or set to `None` in its initial cache check. A concurrent thread may alter the cache before the callback inspects it, so capture the actual callback-time state.

Allowed values:
- ABSENT;
- NONE_SENTINEL;
- MODULE_OBJECT_PRESENT_RACE;
- UNKNOWN.

Do not label an event as a cache hit merely because the module appears in a later snapshot.

A normal cache-hit import is not observed by the audit event. Its source callsite can remain SOURCE_DECLARED; a module snapshot can show the target loaded; the exact invocation of that cached import remains unknown.

## 7. Receipt digest and integrity

### 7.1 Receipt identity

`ReceiptIdentity = commit + root_tree + workflow_run + job + attempt + runtime_version + command + invocation_nonce`

### 7.2 Raw receipt digest

The raw receipt digest binds:
- schema version;
- source commit/tree;
- workflow/job/attempt;
- exact Python version and implementation;
- command and discovery context;
- hook installation sentinel;
- ordered audit events;
- before/after module snapshots;
- sanitized path snapshots;
- telemetry error and overflow counters.

Use canonical JSON serialization and SHA-256. Do not include secrets, full home paths or arbitrary object reprs.

### 7.3 Semantic projection digest

Because timestamps, process tokens and module object tokens vary per run, compute a separate semantic projection over:
- normalized event names;
- requested module names;
- matched source edge IDs;
- normalized caller path/line;
- module origin identities;
- outcome states;
- path-order classifications.

The semantic digest supports comparison across Python 3.12 and 3.13 without pretending the raw receipts should be byte-identical.

## 8. Limits and failure attribution

- Cache-hit import statements are not visible to the audit event; source inventory remains necessary.
- importlib.import_module/reload and manual loader paths may bypass the C audit event.
- C-extension callers may have no Python source frame.
- An import event with no module in the final snapshot does not prove failure.
- A loader/test loader error can prove failure only when it includes the relevant module name and invocation context.
- Caught exceptions inside a test may not appear in unittest loader errors.
- A `find_spec` call is a discovery query, not an import attempt.
- A temporary `sys.modules` patch may be restored before the final snapshot; source evidence is required.
- A changed `sys.path` can alter resolution without any custom finder.

## 9. Acceptance vectors for caller/path integrity

- [ ] Cache-miss event records a caller frame when a Python import statement initiated it.
- [ ] C-originated import records NO_PYTHON_CALLER without failure.
- [ ] Caller stack is bounded and excludes local variable values.
- [ ] Runtime source path and line map to a pinned source span or are classified external/unknown.
- [ ] Import event for `scripts.audit_engine_dependencies` captures pre-insertion sys.path.
- [ ] AFTER_DISCOVERY snapshot captures repository root inserted by that module.
- [ ] Later import events capture the changed path ordering on cache misses.
- [ ] Benchmark alias import spellings remain distinct until runtime module identity proof.
- [ ] Cache-hit imports do not create fabricated audit events.
- [ ] Audit-hook buffer overflow marks receipt PARTIAL.
- [ ] Concurrent events receive unique sequence numbers.
- [ ] Receipt raw and semantic digests are independently reproducible from stored records.

## 10. Findings

- **RIMP014:** audit event filename is `None`; caller frame metadata is needed for source attribution.
- **RIMP015:** bounded caller frames can map cache-miss events to source spans without importing modules.
- **RIMP016:** sys.path mutations must be represented as ordered path-state deltas, not unordered sets.
- **RIMP017:** audit event for a module import precedes execution of that module's body; post-import snapshots are required to observe module-level path mutation.
- **RIMP018:** cache-hit requests remain invisible to the audit event; do not fabricate per-call observations.
- **RIMP019:** receipt completeness depends on bounded-buffer overflow, callback errors, sentinel confirmation and event sequence integrity.

## 11. Current status and authorization

- Caller/source-span attribution and event-time path state schemas are defined.
- Import-time `sys.path` mutations are linked to before/after snapshots.
- Event ordering, concurrency, overflow, sanitization and digest requirements are specified.
- No audit hook, runtime probe, tests, fixtures, parser, workflow, source, dependencies, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 12. Next batch

**Batch 356 — PR0 Runtime Probe Threat Model, Audit Hook Failure Modes and Import-Path Mutation Causality Matrix.**

- Analyze whether a Python-level audit hook can perturb or deadlock import processing under concurrent test imports.
- Define failure modes for pre-existing audit hooks, callback exceptions, buffer overflow, recursive imports and native warnings.
- Specify a minimal disposable-process experiment that validates cache-miss versus cache-hit behavior and path mutation ordering.
- Define privacy-safe capture and deterministic cleanup guarantees.
- Documentation-only; no runtime probe, audit hook, tests, fixtures, parser, workflow, source, dependencies, merge or deployment changes.
