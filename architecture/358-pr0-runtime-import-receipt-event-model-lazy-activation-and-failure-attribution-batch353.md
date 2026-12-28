# PR0 Runtime Import Receipt Event Model, Lazy Activation Evidence and Failure Attribution — Batch 353

**Document ID:** MINDLOOM-ARCH-358  
**Research batch:** 353  
**Status:** IN_RESEARCH / DRAFT — runtime event contract; no audit hook or probe installed  
**Pinned baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 350–357

---

## 1. Executive result

A runtime import receipt needs more than a post-run `sys.modules` snapshot. The snapshot shows what remains cached, but it cannot by itself distinguish:
- an import never requested;
- an import requested and failed before cache insertion;
- a successful import later removed from `sys.modules`;
- an optional lazy import whose activation path was never reached;
- a test that temporarily patched `sys.modules`.

For a dedicated CPython 3.12 CI subprocess, the most practical low-intrusion event source is a non-blocking `sys.addaudithook` that records the CPython `import` audit event, combined with before/after `sys.modules` snapshots and unittest loader error records.

This is telemetry, not a sandbox and not a replacement for static source analysis. The hook is process-lifetime and cannot be removed; it must be confined to an isolated subprocess that exits after the receipt is written.

## 2. CPython 3.12 audit event facts

The CPython 3.12 audit event table defines an `import` event with arguments:
- module;
- filename;
- `sys.path`;
- `sys.meta_path`;
- `sys.path_hooks`.

The CPython 3.12 C import implementation raises this event only after the requested module is absent (or set to `None`) in `sys.modules`, immediately before import search/loading. A normal cache hit returns from the cache path before this event. The source call passes the absolute module name, `None` for filename, and the current path/finder/hook objects. Therefore this event is a cache-miss/search-state observation, not a complete record of every import statement or proof the module was resolved or executed.

Official references:
- [Python 3.12 sys.addaudithook and sys.audit](https://docs.python.org/3.12/library/sys.html#sys.addaudithook)
- [Python 3.12 audit events table](https://docs.python.org/3.12/library/audit_events.html)
- [PEP 578 — Python Runtime Audit Hooks](https://peps.python.org/pep-0578/)
- [CPython 3.12 import.c](https://github.com/python/cpython/blob/3.12/Python/import.c)

Important constraints:
- audit hooks can log events, raise exceptions or terminate the process; the telemetry hook must never raise;
- Python-level audit hooks are not a sandbox and can be bypassed by sufficiently powerful code;
- `sys.addaudithook` itself raises an audit event;
- if an existing hook raises RuntimeError during hook installation, the new hook may not be added and the exception may be suppressed; successful installation must be verified with a private sentinel event;
- the hook cannot be removed, so it must run only in a dedicated process.

## 3. Runtime event model

### 3.1 Import event stages

| Stage | Evidence source | What it proves |
|---|---|---|
| IMPORT_CACHE_MISS_AUDIT | CPython `import` audit event | a named request reached the cache-miss import path |
| CACHE_ENTRY_PRESENT | read-only `sys.modules` check inside hook | a cache key existed at event time |
| FINDER_SEARCH | not directly observable from audit event | do not claim from the audit event alone |
| SPEC_RESOLVED | post-event module/spec snapshot or explicit loader receipt | a module spec was resolved |
| MODULE_CACHE_OBSERVED | `sys.modules` snapshot | a module object is present under a key at capture time |
| MODULE_EXECUTION_CONFIRMED | loader-specific evidence or successful post-load state | module loading completed; not guaranteed by audit event alone |
| IMPORT_FAILURE_CONFIRMED | captured exception/loader error with module name | a specific request failed |
| OUTCOME_UNKNOWN | request exists but no success/failure evidence | do not infer from absence alone |

### 3.2 RuntimeImportEvent schema

Required fields:
- `event_schema_version`;
- `event_id`;
- `sequence_number`;
- `monotonic_timestamp_ns`;
- `process_token`;
- `thread_token`;
- `invocation_identity`;
- `event_name`;
- `requested_module_name`;
- `filename_argument`;
- `cache_state_before`: PRESENT, ABSENT, NONE_SENTINEL, UNKNOWN;
- `sys_path_digest`;
- `meta_path_type_list`;
- `path_hook_type_list`;
- `source_edge_match_ids`;
- `runtime_module_object_token` if available;
- `outcome_state`;
- `failure_exception_type` and `failure_module_name` only when captured;
- `capture_phase`.

Do not serialize arbitrary finder object reprs, environment variables, credentials, full home-directory paths or opaque loader state. Store safe type names and repository-relative path projections where possible.

### 3.3 Hook behavior

The audit hook must:
- accept `event` and `args`;
- process only the `import` event plus one private sentinel event;
- append a bounded, immutable event record to a preallocated/bounded in-memory buffer;
- never call importlib or perform another import;
- never mutate `sys.modules`, `sys.path`, `sys.meta_path` or `sys.path_hooks`;
- never raise from its callback;
- on internal capture failure, increment a telemetry-error counter and return;
- avoid blocking I/O during the import callback;
- serialize the buffered receipt only after the test run is complete.

A dropped/overflowed event buffer must mark the receipt PARTIAL. It must never silently discard events and still claim completeness.

## 4. Hook installation proof

Because existing audit hooks can prevent a Python hook from being added:
1. create the dedicated CI subprocess;
2. capture initial runtime metadata and existing finder type names;
3. call `sys.addaudithook` with the non-raising receipt hook;
4. call `sys.audit("mindloom.import_receipt.sentinel", receipt_nonce)`;
5. verify the new hook recorded the sentinel;
6. if the sentinel is missing, mark AUDIT_HOOK_NOT_CONFIRMED and do not claim event completeness;
7. continue the ordinary test command only if the receipt policy allows a partial telemetry run.

The nonce must be non-secret and the sentinel event must not encode user data.

## 5. Combining events with module snapshots

Use three snapshots in one process:
- BEFORE_DISCOVERY;
- AFTER_DISCOVERY;
- AFTER_EXECUTION.

The event stream records import requests. The snapshots record module objects still present in the cache.

This combination supports:
- audit request + module present after discovery → observed import resolution;
- audit request + loader error → confirmed import failure;
- audit request + no module and no error → outcome unknown;
- module appears after execution but not discovery → lazy import activated during tests;
- module appears in initial snapshot → preloaded runtime dependency;
- module is absent after execution but request was observed → could have failed, been removed or been temporarily patched; requires additional evidence.

Python removes a failing module's cache entry when its loader execution fails, while successfully loaded side-effect modules can remain. Thus post-run absence cannot distinguish never-attempted from failed without the event/error evidence.

## 6. Coverage for MindLoom's import patterns

### 6.1 GlobalCore dynamic factory

Source:
- `src/engines/global_core.py:61`;
- one `__import__` call site;
- bounded subject map contains 25 engine modules.

Expected receipt:
- one or more `IMPORT_REQUESTED` events for names `src.engines.<module_stem>`;
- match each requested name to the static 25-target set;
- compare module object/spec origin to the pinned tree path;
- do not force-load all 25 engines solely to complete the graph.

The existing subject capability matrix test may naturally instantiate many/all engines, but only runtime receipts can establish which modules were actually imported in that run.

### 6.2 Optional scientific and language libraries

Lazy source edges include RDKit, SymPy, ChemPy, Cantera, SciPy, spaCy, pandas, pyBKT, river, pypdf, python-docx and voice providers.

Rules:
- an import request event is recorded only when the relevant code path actually invokes import;
- if the capability path is not reached, classify LAZY_NOT_OBSERVED;
- if `find_spec` is used, record it as a discoverability probe, not a package import;
- a package being discoverable does not prove its native extension loads;
- a test mock in `sys.modules` must be classified as a fake/test module if the runtime snapshot can observe it.

### 6.3 Dynamic SciPy metadata calls

The two `__import__("scipy")` calls in `statistics_engine.py` are literal target call sites. If SciPy is already cached, the CPython C import path returns from `sys.modules` before `import_find_and_load`; no `import` audit event is emitted for that cache hit. The source callsite and cache snapshot still describe the possible dependency, but not the individual request. Do not count each call as a distinct module load.

### 6.4 Test-only imports and strings

- `__import__("fastapi")` and `__import__("pathlib")` are executable test call sites.
- Adversarial strings containing `__import__` are not import events unless a test actually evaluates them as code; current source uses them as data passed to safety validators.
- A runtime event from the string fixtures would indicate a serious unexpected execution path and should be investigated.

## 7. Failure attribution

### 7.1 Evidence levels

| Level | Evidence | Permitted conclusion |
|---|---|---|
| F0 | static import edge only | source declares a request |
| F1 | audit request event | import was requested |
| F2 | matching module object/spec observed | module became available in cache |
| F3 | loader/test loader error captured with module name | import failure confirmed |
| F4 | successful dependent test/operation with module identity | dependent code path executed successfully |
| F5 | domain capability output verified by independent oracle | import success plus domain correctness evidence |

Do not report a failed import at F1 or an unused module at F0.

### 7.2 Error records

For confirmed failures, record:
- requested module name;
- source edge ID;
- exception class;
- `ModuleNotFoundError.name` and `path` if present;
- loader/test loader context;
- import event ID;
- traceback digest or sanitized frame summary;
- whether failure was expected (optional dependency skip) or unexpected.

Avoid storing full tracebacks containing absolute paths or secrets unless retained in a protected CI artifact.

### 7.3 Find-spec outcomes

The current `library_readiness._available` helper calls top-level `find_spec` and returns a boolean. Its output means only that a finder returned a spec. It does not prove:
- module code was executed;
- extension DLLs/shared libraries load;
- transitive imports succeed;
- adapter code uses the package;
- capability output is correct.

A future structured receipt should record `FIND_SPEC_TRUE`, `FIND_SPEC_FALSE` or `FIND_SPEC_EXCEPTION` separately from IMPORT_REQUESTED and MODULE_EXECUTION_CONFIRMED.

## 8. Import instrumentation strategy comparison

| Strategy | Captures | Main limitation | Recommendation |
|---|---|---|---|
| Static AST/source graph | all source-declared imports, including lazy/unreached | no runtime outcome | required baseline |
| Before/after `sys.modules` snapshots | cached modules and duplicate origins | misses failed/transient imports | required companion |
| Python audit hook | CPython import requests and search state | not proof of resolution; process-lifetime hook; implementation-specific | preferred optional runtime telemetry in isolated CI |
| Custom MetaPathFinder wrapper | finder searches/spec results | mutates import order and can alter behavior | not default; only a dedicated experiment |
| Custom loader wrapper | loader entry/exit and execution failures | invasive and can change loader semantics | avoid for baseline receipt |
| `sys.setprofile` | Python/C call and exception events in current thread | thread-specific, overhead, noisy and not a complete import protocol | fallback only for targeted diagnosis |
| Console log parsing | human-readable outcomes | interleaving/format drift | diagnostic only, never canonical |

Audit hooks are for observation, not security enforcement. Python's documentation explicitly warns that Python-level audit hooks are not a sandbox and can be bypassed by sufficiently powerful code.

## 9. Test-specific import-state mutations

Source contains temporary `patch.dict(sys.modules, ...)` contexts in:
- `tests/test_learning_analytics.py`;
- `tests/test_pdf_knowledge_ingestion.py`;
- `tests/test_voice_alignment.py`.

The import receipt must distinguish:
- normal import request;
- test fake module present in `sys.modules`;
- explicit `None` sentinel simulating unavailable module;
- post-context restoration.

A post-execution snapshot alone may miss the temporary state. Static source records are therefore required even when runtime snapshots are collected.

## 10. Completeness and integrity invariants

- Every captured import audit event has one unique sequence number.
- The audit hook sentinel confirms installation before any completeness claim.
- Event-buffer overflow or hook callback error makes the receipt PARTIAL.
- Every event is linked to a source edge or explicitly classified EXTERNAL/UNKNOWN.
- Every runtime module object has a receipt-local identity token.
- Module request, cache observation and successful execution are separate states.
- Failed imports require exception/loader evidence; absence from `sys.modules` is insufficient.
- Lazy imports not observed in one run remain LAZY_NOT_OBSERVED, not FAILED.
- `find_spec` is not counted as module import.
- Test mocks and string-literal hostile inputs are not treated as production imports.
- Runtime receipts bind to commit/tree/workflow/job/attempt/Python version.
- Audit hook telemetry is limited to a dedicated test subprocess and never installed in the production app process.

## 11. Findings

- **RIMP001:** CPython 3.12 `import` audit event provides request/search-state evidence, not final resolution.
- **RIMP002:** `sys.addaudithook` is process-lifetime and must be isolated to a subprocess.
- **RIMP003:** hook installation must be verified by a sentinel event because existing hooks can suppress installation.
- **RIMP004:** import failure attribution requires exception/loader evidence; post-run cache absence is ambiguous.
- **RIMP005:** static lazy import edges and runtime observations must remain separate graph projections.
- **RIMP006:** find_spec availability checks are not package-import success.
- **RIMP007:** console output is not a reliable import-event or test-outcome receipt.

## 12. Current status and authorization

- Runtime import event model and failure attribution levels are specified.
- Audit-hook, snapshot and custom finder/loader strategies are compared.
- Lazy GlobalCore and optional library activation evidence is defined without forcing imports.
- No audit hook, runtime probe, tests, fixtures, parser, workflow, source, dependency, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 13. Next batch

**Batch 354 — PR0 Import Telemetry Strategy Selection, Audit-Hook Completeness and Runtime Probe Acceptance Plan.**

- Compare CPython audit hook coverage against the exact import mechanisms used in the pinned source.
- Identify importlib API paths and cached imports that the audit event may not fully represent.
- Define a safe isolated subprocess experiment and acceptance vectors without running it.
- Specify how runtime receipts are versioned and compared between Python 3.12 and 3.13.
- Documentation-only; no audit hook, runtime probe, tests, fixtures, parser, workflow, source, dependencies, merge or deployment changes.


## Correction recorded in Batch 354

The CPython 3.12 C source shows that `PyImport_ImportModuleLevelObject` checks `sys.modules` first and calls `import_find_and_load` only when the cache lookup misses or finds a `None` sentinel. The audit event is emitted inside `import_find_and_load`. Therefore:
- normal `import` / `__import__` cache hits do **not** emit the `import` audit event;
- cache-miss attempts can emit the event before finder search;
- the event is not a complete import-call log.

The same control flow was verified in CPython 3.13. Batch 354 refines the audit-hook coverage model accordingly. This correction supersedes any broader interpretation of IMPORT_REQUESTED in this batch.
