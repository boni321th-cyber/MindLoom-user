# PR0 Import Telemetry Strategy Selection, Audit-Hook Completeness and Runtime Probe Acceptance Plan — Batch 354

**Document ID:** MINDLOOM-ARCH-359  
**Research batch:** 354  
**Status:** IN_RESEARCH / DRAFT — CPython audit-hook coverage refined; no runtime probe executed  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 352, 353 and 358

---

## 1. Executive result

A deeper review of CPython 3.12 and 3.13 source reveals an important limitation that narrows Batch 353's audit-hook claims:

**The CPython `import` audit event is emitted on the cache-miss path, not for every import operation.**

In `PyImport_ImportModuleLevelObject`, CPython first checks `sys.modules`. If a module object is already cached, it returns through the cache path. Only when the cache lookup misses or finds a `None` sentinel does it call `import_find_and_load`, where the `import` audit event is emitted.

Additional blind spots:
- `importlib.import_module` calls `_bootstrap._gcd_import` directly and does not traverse the C `import_find_and_load` audit-event path;
- `importlib.util.find_spec` performs finder discovery without importing the target and does not create an `import` event;
- `importlib.reload` and direct `spec_from_file_location` / loader execution are not complete import-request events;
- direct `sys.modules` mutation or a test fake already in the cache bypasses the cache-miss event.

Therefore the audit hook is useful for **observed cache-miss import attempts**, but it is not a complete import-call log. Static source inventory remains authoritative for possible call sites; runtime snapshots remain authoritative only for modules present at capture time.

## 2. CPython 3.12 source proof

### 2.1 Cache check precedes the audit event

In CPython 3.12 `Python/import.c`, `PyImport_ImportModuleLevelObject`:
- calls `import_get_module(tstate, abs_name)`;
- if a module object is present and is not `None`, it ensures initialization and uses the cached module;
- otherwise it calls `import_find_and_load`.

Source lines: 2864–2878 in the pinned CPython 3.12 branch.

The audit event is inside `import_find_and_load` at lines 2757–2765. This means ordinary cache hits bypass the audit event entirely.

### 2.2 Audit event arguments

The C implementation passes:
- absolute module name;
- `None` for filename;
- current `sys.path`;
- current `sys.meta_path`;
- current `sys.path_hooks`.

The audit event table lists the filename argument, but the current C call supplies `None`. Do not depend on the event's filename field to identify the resolved source file.

Source:
- [CPython 3.12 Python/import.c](https://github.com/python/cpython/blob/3.12/Python/import.c)

## 3. CPython 3.13 parity

The same control flow was checked in CPython 3.13:
- cache lookup precedes the call to `import_find_and_load`;
- the audit event is emitted inside `import_find_and_load`;
- cache hits bypass that event;
- the event arguments remain module name, `None` filename, `sys.path`, `sys.meta_path` and `sys.path_hooks`.

Source:
- [CPython 3.13 Python/import.c](https://github.com/python/cpython/blob/3.13/Python/import.c)

The main test workflow uses Python 3.12 and the dependency-audit workflow uses Python 3.13. The event semantics are aligned at this source level, but exact runtime patch versions still need to be captured in receipts.

## 4. Coverage matrix by import mechanism

| Mechanism | Cache-miss `import` audit event | Cache-hit event | Runtime snapshot usefulness | Completeness |
|---|---|---|---|---|
| `import x` statement | yes, when C import path reaches finder | no | shows cached module after import | PARTIAL |
| `from x import y` | yes for uncached module/submodule search | no | shows loaded package/submodule | PARTIAL |
| built-in `__import__(...)` | yes on cache miss | no | shows resulting module if still cached | PARTIAL |
| `importlib.import_module(...)` | no C import audit event on its direct `_gcd_import` path | no | shows successful loaded module | PARTIAL |
| `importlib.util.find_spec(...)` | no import event; finder search only | not applicable | may show no target module because it was not imported | NOT_AN_IMPORT |
| `importlib.reload(module)` | no complete import request event | not applicable | module remains present; execution may be repeated | PARTIAL |
| `spec_from_file_location` + `module_from_spec` + `exec_module` | no standard import event guaranteed | not applicable | may show module if caller inserts it | OUTSIDE_STANDARD_IMPORT_PATH |
| direct `sys.modules[name] = module` | no | not applicable | shows injected object if still present | CACHE_MUTATION |
| `sys.modules[name] = None` then import | yes if import falls through to cache-miss path | not applicable | failure may leave no module entry | PARTIAL |
| C API import through `PyImport_ImportModule` | yes when it reaches the C cache-miss path | no | shows resulting module | PARTIAL |

"Yes" means the mechanism reaches the CPython C path that emits the event on cache miss. It does not mean every call emits an event.

## 5. importlib.import_module proof

CPython 3.12 `Lib/importlib/__init__.py` defines:

`import_module(name, package=None) → _bootstrap._gcd_import(...)`

The `_gcd_import` path in `Lib/importlib/_bootstrap.py` calls `_find_and_load` directly. The Python bootstrap implementation does not emit the C `import` audit event on this path.

Source:
- [CPython 3.12 Lib/importlib/__init__.py](https://github.com/python/cpython/blob/3.12/Lib/importlib/__init__.py)
- [CPython 3.12 Lib/importlib/_bootstrap.py](https://github.com/python/cpython/blob/3.12/Lib/importlib/_bootstrap.py)

No `importlib.import_module` or `importlib.reload` call site was found in the 134 Python files in the pinned repository source screen. This narrows the repository-local risk, but third-party dependencies may use these APIs.

## 6. Impact on MindLoom's known call sites

| Source call site | Audit-hook expectation | Why |
|---|---|---|
| `global_core.py:61` dynamic 25-engine `__import__` | event only if requested engine is not cached | a subject module imported earlier by tests may be a cache hit |
| `statistics_engine.py:149,445` SciPy `__import__` | event only if SciPy is not cached | SciPy may already be loaded by another capability/test |
| `test_rate_limiting.py:197` FastAPI `__import__` | likely cache-hit path | FastAPI was imported at test module top level |
| `test_gemini_voice_provider.py:86` pathlib `__import__` | event only if pathlib is not cached | standard library may have loaded it earlier |
| `library_readiness.py` `find_spec` | no import audit event | package discoverability, not import |
| `test_chemistry_optional_adapters.py` `find_spec` | no import audit event | optional package discoverability |
| test `patch.dict(sys.modules, ...)` | no event for the mapping mutation | direct cache mutation; subsequent import may return fake/cache value without event |

The audit hook cannot be used to count how often these source call sites execute. It can only record qualifying cache-miss import paths.

## 7. Corrected runtime graph strategy

Use three evidence projections:

### G-STATIC — Source-declared import graph
- complete for the pinned source tree only when AST extraction and target resolution pass;
- includes eager, lazy, dynamic, find_spec and direct sys.modules mutation edges;
- records exact source call sites and bounded dynamic targets.

### G-AUDIT — Cache-miss import-attempt graph
- contains only CPython import audit events observed after hook installation;
- includes event-time search path/finder metadata;
- excludes normal cache hits and importlib API paths that bypass the C audit event;
- records only observed events, not inferred missing events.

### G-CACHE — Runtime module-cache graph
- captures modules present in sys.modules at defined phases;
- detects same-file/different-module-name aliases and external origins;
- does not prove how or when each module entered the cache.

No one projection can be called a complete runtime import call graph. The union supports reconciliation but still has blind spots for failed/caught imports and direct loader/cache operations.

## 8. Corrected status model

Replace generic IMPORT_REQUESTED with:
- `CACHE_MISS_IMPORT_AUDIT_OBSERVED`;
- `CACHE_HIT_IMPORT_NOT_AUDITED` only when a separate callsite/runtime mechanism proves a cache-hit call;
- `IMPORTLIB_API_CALL_SOURCE_DECLARED`;
- `FIND_SPEC_CALL_SOURCE_DECLARED`;
- `DIRECT_MODULE_CACHE_MUTATION_SOURCE_DECLARED`;
- `MODULE_PRESENT_IN_SNAPSHOT`;
- `IMPORT_FAILURE_CONFIRMED`;
- `REQUEST_OUTCOME_UNKNOWN`.

Do not create CACHE_HIT_IMPORT_NOT_AUDITED solely because a module was already present. A source callsite plus cache snapshot still does not prove the call executed.

## 9. Runtime probe acceptance plan (design only)

A future isolated subprocess experiment should compare Python 3.12 and 3.13 with these cases:

| Case | Operation | Expected audit result | Expected cache/snapshot result |
|---|---|---|---|
| P01 | import an uncached standard module | one cache-miss audit event | module appears |
| P02 | import same module again | no second event | same cached module remains |
| P03 | `__import__` of an uncached module | cache-miss event | module appears |
| P04 | `importlib.import_module` of an uncached module | no C import audit event | module appears |
| P05 | `find_spec` for an uncached top-level module | no import event | target need not appear in sys.modules |
| P06 | `__import__` of a deliberately absent name, caught by caller | cache-miss event | no successful module; explicit caught exception evidence required |
| P07 | put a fake module in sys.modules, then import it | no cache-miss event | fake module is returned |
| P08 | set sys.modules entry to None, then import | cache-miss event | import failure expected |
| P09 | manual spec/loader execution | no standard C import event guaranteed | module state depends on explicit insertion |
| P10 | repeat cases under 3.13 | same semantic distinctions | compare full runtime versions |

These are acceptance vectors only. No probe was executed in this batch.

## 10. Strategy decision

- **Keep static AST/source graph as the authoritative inventory of possible import call sites.**
- **Use audit hooks only as an optional cache-miss telemetry stream** in a dedicated subprocess.
- **Use module snapshots for loaded module identity/origin**, not for call counts.
- **Do not add custom finder/loader wrappers** to the baseline receipt; they alter the import system and still cannot account for cache hits without more invasive instrumentation.
- **Do not replace builtins.__import__** or monkeypatch importlib functions to obtain complete call counts; this changes semantics and may miss C-level callers.
- **Do not claim a complete runtime import graph** from these three projections.

## 11. Correction to Batch 353

Batch 353's earlier sentence suggesting that a cached `__import__("scipy")` call could still emit the audit event was too broad. CPython 3.12 and 3.13 check `sys.modules` before entering `import_find_and_load`. A normal cache hit bypasses the audit event.

The Batch 353 document has been updated with this correction. The event name and completeness claims are now explicitly limited to cache-miss import attempts.

## 12. Findings

- **RIMP008:** CPython `import` audit event is emitted on cache-miss path, not on normal cache hits.
- **RIMP009:** `importlib.import_module` uses `_gcd_import` directly and does not use the C audit-event path.
- **RIMP010:** `find_spec`, reload and direct spec/loader operations are not complete import-request telemetry.
- **RIMP011:** the audit event's filename argument is `None` in the inspected CPython 3.12/3.13 C implementation.
- **RIMP012:** runtime import telemetry must be split into source graph, cache-miss audit graph and module-cache graph.
- **RIMP013:** no single non-invasive mechanism currently provides a complete record of every import statement, cache hit, direct cache mutation and loader operation.

## 13. Current status and authorization

- CPython 3.12 and 3.13 cache/audit behavior compared at source level.
- Audit-hook completeness narrowed to cache-miss events.
- importlib API and find_spec blind spots documented.
- A ten-case isolated probe acceptance plan is specified but not run.
- No audit hook, runtime probe, tests, fixtures, parser, workflow, source, dependencies, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 14. Next batch

**Batch 355 — PR0 Import Event Caller Attribution, Test Discovery Path Mutations and Runtime Receipt Integrity.**

- Define safe caller/source-span attribution for cache-miss audit events without importing or modifying modules.
- Reconcile test/tooling `sys.path` mutations with event-time search path digests.
- Define how to represent cache hits as unknown unless a source callsite is separately observed.
- Specify event-buffer ordering, thread safety, overflow and receipt digest rules.
- Documentation-only; no audit hook, runtime probe, tests, fixtures, parser, workflow, source, dependencies, merge or deployment changes.
