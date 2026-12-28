# PR0 Module Alias Runtime-Proof Design and Import-Mode-Safe Test Manifest — Batch 351

**Document ID:** MINDLOOM-ARCH-356  
**Research batch:** 351  
**Status:** IN_RESEARCH / DRAFT — read-only runtime proof design; no probe or source changes  
**Pinned baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 345, 350 and 355

---

## 1. Executive result

The source review has identified a high-confidence same-file/different-name alias candidate:

- `tests/test_subject_topic_benchmark.py:3` imports `subject_topic_benchmark`;
- `tests/test_learning_benchmark.py:4` imports `tests.subject_topic_benchmark`;
- `tests/test_subject_topic_quality.py:5,23` imports `tests.subject_topic_benchmark`.

The physical source is `tests/subject_topic_benchmark.py`. Static evidence alone cannot prove whether the running interpreter loaded one module object or two. A read-only runtime receipt can prove this by inspecting already-loaded `sys.modules` entries after unittest discovery.

The probe must not import additional modules, mutate `sys.modules`, change `sys.path`, call reload, or call `find_spec` for unknown dotted names. It is a diagnostic over the import state that the normal test loader has already created.

## 2. Python import-system facts relevant to the proof

Python's import system:
- caches module objects in `sys.modules` keyed by fully qualified module name;
- checks `sys.modules` before performing a new search;
- may create separate module objects when the same source is loaded under different names;
- exposes module metadata through `__name__`, `__file__`, `__package__`, `__loader__` and `__spec__`;
- supports namespace packages with no ordinary `__init__.py` and potentially no concrete file origin;
- treats `__main__` as a distinct module identity, even when it corresponds to an importable source file.

Official Python 3.12 references:
- [Import system: module cache, loading and namespace packages](https://docs.python.org/3.12/reference/import.html)
- [Importlib: ModuleSpec and module origin](https://docs.python.org/3.12/library/importlib.html#module-importlib.machinery)
- [Importlib.util.find_spec](https://docs.python.org/3.12/library/importlib.html#importlib.util.find_spec)

Important constraints from the specification:
- `module.__file__` and `module.__spec__.origin` are usually equivalent but are not synchronized and may differ.
- `importlib.util.find_spec("pkg.submodule")` automatically imports the parent package when the dotted name is not already in `sys.modules`; it is therefore not a side-effect-free probe for an unloaded child.
- Namespace package `__path__` may contain multiple portions and does not identify one source file.
- Direct execution as a source file can produce `__main__.__spec__ is None`; that module remains distinct from a normal import of the same file.

## 3. Read-only probe boundary

### 3.1 Permitted observations

The future probe may:
- take a snapshot of `tuple(sys.modules.items())`;
- inspect existing module objects only;
- record module key, `__name__`, `__package__`, `__file__`, `__spec__.name`, `__spec__.origin`, loader type and package search locations;
- group already-loaded entries by module object identity within the current process;
- canonicalize existing local file paths;
- compare module metadata before and after normal test discovery;
- compare the post-discovery snapshot with a post-execution snapshot to identify lazy imports.

### 3.2 Forbidden operations

The probe must not:
- import any target module solely to inspect it;
- call `importlib.import_module`, `__import__` or `runpy`;
- call `importlib.reload`;
- call `importlib.util.find_spec` for a dotted module that is not already loaded;
- add, remove, replace or set `sys.modules` entries;
- change `sys.path`, `sys.meta_path`, `sys.path_hooks` or `sys.path_importer_cache`;
- call `invalidate_caches`;
- execute a module by file path;
- patch the import system or install a finder/loader hook.

The static PR0 parser remains a separate process that reads source only and never imports application or test modules.

## 4. Runtime snapshot schema

### 4.1 ModuleEntry

| Field | Meaning |
|---|---|
| `snapshot_id` | Stable receipt-local snapshot identifier |
| `sys_modules_key` | Exact key from `sys.modules` |
| `module_object_token` | Receipt-local token grouping keys that point to the same object; never persisted as raw `id()` |
| `module_name` | `module.__name__` |
| `module_package` | `module.__package__` |
| `module_file_raw` | Exact `module.__file__` if present |
| `module_file_canonical` | Canonical local path if safely resolvable |
| `spec_name` | `module.__spec__.name` if available |
| `spec_origin_raw` | Exact `module.__spec__.origin` if available |
| `spec_origin_canonical` | Canonical local path if it denotes a file |
| `loader_type` | Qualified loader class name |
| `package_search_locations` | Sorted `submodule_search_locations` or `module.__path__` snapshot |
| `module_kind` | SOURCE_FILE, EXTENSION, BUILTIN, FROZEN, NAMESPACE, ZIP_MEMBER, MAIN, UNKNOWN |
| `origin_consistency` | MATCH, DIFFERENT, MISSING, NOT_APPLICABLE |
| `capture_phase` | BEFORE_DISCOVERY, AFTER_DISCOVERY, AFTER_EXECUTION |

### 4.2 Process-local identity token

Do not persist raw `id(module)`; it is process-specific and may be reused after object destruction. Instead:
1. iterate a stable sorted list of `sys.modules` keys;
2. group keys by object identity during the snapshot;
3. assign tokens `OBJ000001`, `OBJ000002`, ... in deterministic first-key order;
4. store the keys associated with each token.

This distinguishes:
- one module object stored under multiple keys;
- two separate module objects whose origins point to the same source file.

## 5. Path canonicalization

### 5.1 Local source files

Capture both the raw path and canonicalized path. For existing filesystem paths:
- use an absolute path;
- resolve symlinks where the platform allows;
- apply platform-aware normalization (case normalization on case-insensitive platforms);
- use `os.path.samefile` where available to confirm two existing paths refer to the same file;
- preserve the original path spelling and never replace it with the canonical spelling in source evidence.

A canonical path is an equivalence aid, not a source identity by itself. Blob SHA and commit remain the authoritative source version.

### 5.2 Non-filesystem origins

- Built-in/frozen modules: use module kind and spec origin; no file-path grouping.
- Namespace packages: compare package search locations as a set of portions; do not require a single `__file__`.
- Zip imports: preserve archive origin and internal member identity; do not reduce to archive path alone.
- Custom loaders or URL-backed origins: classify as CUSTOM_ORIGIN and avoid filesystem-only assumptions.
- Missing `__file__` or `__spec__`: record missing metadata, do not synthesize it.

### 5.3 Attribute divergence

Because `__file__` and `__spec__.origin` can diverge, the probe must record both. If they differ after safe canonicalization:
- emit MODULE_ORIGIN_ATTRIBUTE_DIVERGENCE;
- retain both values;
- do not silently choose one;
- require reviewer adjudication before declaring a same-source alias.

## 6. Collision classifications

| Code | Condition | Interpretation |
|---|---|---|
| MODR001 SAME_OBJECT_MULTIPLE_KEYS | Two or more `sys.modules` keys point to the same module object | Alias keys; no duplicate module execution proven |
| MODR002 DIFFERENT_OBJECTS_SAME_SOURCE | Distinct module objects resolve to the same canonical source file | Strong duplicate-import proof |
| MODR003 SAME_SOURCE_DIFFERENT_SPEC_NAMES | Same source path, different `__spec__.name` values | Separate import identities |
| MODR004 MAIN_AND_IMPORT_SAME_SOURCE | `__main__` and an importable module point to same source | Separate module identities; possible double execution |
| MODR005 ORIGIN_ATTRIBUTE_DIVERGENCE | `__file__` and `__spec__.origin` disagree | Ambiguous origin; do not auto-merge |
| MODR006 NAMESPACE_PORTION_OVERLAP | Namespace packages have overlapping search locations | Package-portion overlap, not necessarily duplicate module |
| MODR007 SAME_NAME_DIFFERENT_ORIGIN | Same module key is observed in separate invocation snapshots with different origin | Environment/search-root drift |
| MODR008 MODULE_SOURCE_NOT_IN_PINNED_TREE | Loaded module path has no matching pinned tree path | External/generated/editable install candidate |
| MODR009 IMPORT_ERROR_PLACEHOLDER | `sys.modules` entry is None or a loader error record exists | Failed import state; not a module object |

A finding is based on exact process-local evidence. Static import spellings alone create CANDIDATE findings, not MODR002 runtime proof.

## 7. Probe timing and same-process discipline

Recommended future test-runner sequence:

1. Start a dedicated CI test subprocess with pinned commit, Python version, working directory and environment profile.
2. Capture a baseline module snapshot before discovery.
3. Construct the exact `unittest.TestLoader` configured for the current workflow.
4. Call discovery once; do not run a second discovery solely for the probe.
5. Recursively enumerate the returned suite and record exact `test.id()` values.
6. Capture AFTER_DISCOVERY module snapshot.
7. Run the same suite object with the approved runner.
8. Capture AFTER_EXECUTION module snapshot for lazy imports.
9. Compare source origins and module-object tokens across phases.
10. Emit a receipt without changing any import state.

The current workflow uses `python -m unittest discover -s tests -v`. A future wrapper must preserve its effective discovery root, pattern, top-level import names and ordering unless a separately reviewed import-mode migration is approved.

## 8. Application to MindLoom's benchmark alias

Expected source spellings:
- `subject_topic_benchmark`;
- `tests.subject_topic_benchmark`.

Expected source path:
- `tests/subject_topic_benchmark.py`.

Runtime proof outcomes:

| Runtime observation | Result |
|---|---|
| Both keys present; different object tokens; same canonical path | MODR002 + MODR003 confirmed |
| Both keys present; same object token | MODR001; aliases share one module object |
| Only one key present | Static alias candidate not realized in this invocation |
| One key resolves to another file | MODR007 or MODR008; investigate search-root shadowing |
| Package-qualified key is namespace portion or origin absent | classify package metadata; do not infer duplicate source |

No such runtime probe has been run. This batch defines the evidence needed; it does not claim the alias collision is already runtime-confirmed.

## 9. Import-mode-safe remediation analysis

### Option A — Normalize helper import to package-qualified name

Change the bare import in `tests/test_subject_topic_benchmark.py` to `from tests.subject_topic_benchmark import assess_teaching_sequence`.

Advantages:
- aligns with `test_learning_benchmark.py` and `test_subject_topic_quality.py`;
- preserves the existing unittest discovery command;
- no new dependency or runner change.

Risk:
- test module import roots must continue to include the repository root; current package-qualified imports already depend on that condition.

### Option B — Use explicit project-root discovery

Change the command to include `-t .`, so test modules are imported as `tests.test_...`, then normalize helper imports to package-qualified names.

Advantages:
- one consistent package-qualified identity for test modules and helpers.

Risks:
- changes all unittest module IDs and historical result identities;
- may expose other bare imports that currently rely on the `tests` directory being on `sys.path`;
- requires full import-graph and test receipt review.

### Option C — Keep current imports and monitor runtime identity

Advantages:
- zero source diff.

Risks:
- leaves possible duplicate module state;
- receipt must report if both module objects are loaded;
- not a permanent normalization.

No remediation is selected or applied. Option A is the smallest candidate if the runtime proof confirms two module objects from the same source.

## 10. Safety and limitations

- A snapshot reads current module metadata; it does not prove import-time side effects were safe.
- A module may alter its own `__file__` or `__spec__`; record divergence and do not trust one field blindly.
- Namespace packages can have multiple portions and dynamic search paths.
- A custom importer can load code from a non-filesystem source.
- The same module object may be aliased under multiple keys; this is not equivalent to duplicate execution.
- Different module objects may have the same origin but intentionally be loaded in separate processes; InvocationIdentity prevents false duplicate findings across processes.
- Importing a module to inspect it is not allowed in the static parser.
- Calling `find_spec` for an unloaded dotted module can import its parent; it is excluded from the read-only probe.

## 11. Acceptance criteria

- [ ] Probe reads `sys.modules` without modifying it.
- [ ] Probe never imports or reloads modules.
- [ ] Probe never calls `find_spec` for unloaded dotted names.
- [ ] Both `__file__` and `__spec__.origin` are recorded.
- [ ] Same-object aliases are distinguished from distinct objects with same source.
- [ ] Namespace packages are classified by search locations.
- [ ] `__main__` is treated as a distinct module identity.
- [ ] Canonical path matching is platform-aware and source SHA remains authoritative.
- [ ] BEFORE_DISCOVERY, AFTER_DISCOVERY and AFTER_EXECUTION snapshots use one process identity.
- [ ] Runtime findings bind to commit/tree/workflow/job/attempt/Python version.
- [ ] Static alias candidates are not reported as runtime-confirmed without a receipt.

## 12. Findings

- **MODR001–009:** runtime module alias and origin finding taxonomy defined.
- **MODR010:** same source file imported under bare and package-qualified names requires runtime object-identity proof.
- **MODR011:** `__file__` and `__spec__.origin` must both be captured; they are not guaranteed synchronized.
- **MODR012:** `find_spec` for an unloaded dotted child is not a pure read-only observation because it imports the parent.
- **MODR013:** `__main__` must be separated from ordinary import identity.
- **MODR014:** namespace packages need search-location comparison rather than file-only origin logic.

## 13. Current status and authorization

- Static benchmark alias candidate remains unverified at runtime.
- A read-only runtime proof schema and safe capture sequence are specified.
- Import-mode remediation options are documented but not selected.
- No runtime probe, tests, fixtures, parser, workflow, source, dependency, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 14. Next batch

**Batch 352 — PR0 Static-to-Runtime Import Graph Reconciliation, Lazy Import Coverage and Custom Finder Boundary.**

- Define the relation between source import edges and runtime `sys.modules` observations.
- Cover conditional/lazy/dynamic imports and imports that are never reached.
- Specify import hook/finder/loader visibility limits and namespace package reconciliation.
- Define graph edge statuses for source-declared, runtime-observed, attempted-failed, never-loaded and external-origin modules.
- Documentation-only; no runtime probe, parser, tests, fixtures, workflow, source, dependencies, merge or deployment changes.
