# PR0 Import Graph Integrity, Duplicate Module Identity and Source-Root Ambiguity Audit — Batch 336

**Document ID:** MINDLOOM-ARCH-341  
**Research batch:** 336  
**Status:** PARTIAL — known module identities analyzed; full-tree and runtime search paths remain unverified  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 337–340

---

## 1. Executive result

This batch audits the difference between a source file path, a Python module name, a package identity and a runtime search-path result.

The key safety rule is:

**One file path is not necessarily one module identity, and one module name is not necessarily one file path.**

A Python process can load the same source file under two different names if different sys.path roots or import spellings expose it twice. That can create distinct sys.modules entries, class identities and module-level state. A static inventory must record possible identities and path roots separately; it must not merge them because their source bytes happen to match.

New exact package-path findings:
- src/__init__.py exists: regular src package.
- tests/__init__.py exists: regular tests package.
- src/engines/__init__.py does not exist at the exact pinned path: namespace-package candidate beneath src.
- api/__init__.py does not exist at the exact pinned path: namespace-package candidate.
- scripts/__init__.py does not exist at the exact pinned path: namespace-package candidate.

Adding tests/__init__.py expands the known-path closure to **90 paths: 69 Python files and 21 non-Python files**. This remains a known-path closure, not a complete repository tree.

## 2. Source acquisition receipt

| Path | Result | SHA / implication |
|---|---|---|
| src/__init__.py | found | ff4fcd729a1a20955a3dae84b377c28571117751; regular src package |
| tests/__init__.py | found | 24fe13a85b786b582c3713d7b569c337e1d664ab; regular tests package |
| src/engines/__init__.py | exact path not found | namespace-package candidate |
| api/__init__.py | exact path not found | namespace-package candidate |
| scripts/__init__.py | exact path not found | namespace-package candidate |
| ai_provider_policy.py at repository root | exact path not found | no root-level target for the fallback at this path |

A 404 from exact-path retrieval establishes that the exact path was not found at the pinned commit. It does not establish that a module is unavailable through namespace-package portions, other search roots, zip files, custom finders or dynamic import behavior.

## 3. Package identity model

### 3.1 Regular packages

- src is a regular package because src/__init__.py exists.
- tests is a regular package because tests/__init__.py exists.

### 3.2 Namespace-package candidates

- src.engines has no __init__.py at the exact path; its modules may be imported as a namespace subpackage under src.
- api has no __init__.py at the exact path; api.index may be imported through a top-level namespace package when repository root is on the search path.
- scripts has no __init__.py at the exact path; tests/test_engine_dependency_audit.py imports scripts.audit_engine_dependencies, which may resolve as a namespace package when repository root is on the search path.

Python 3.12 import-system documentation supports namespace packages without __init__.py, including namespace subpackages nested inside regular packages. The parser should represent NAMESPACE_PACKAGE_CANDIDATE until a complete tree and relevant search roots are known.

### 3.3 Runtime package search context

The import target resolver must distinguish:
- repository root on sys.path;
- src directory on sys.path;
- working directory;
- script/module execution mode;
- namespace package portions;
- zip/virtual import locations;
- custom meta-path finders.

The current static audit does not inspect live sys.path or custom import hooks. It records only source/config evidence that is explicitly fetched.

## 4. Source-root ambiguity and duplicate module identity

### 4.1 Same path, multiple possible module names

The following source path may be exposed under different module names if the search path changes:
- src/ai_engine.py → src.ai_engine when repository root is on sys.path;
- src/ai_engine.py → ai_engine when src directory is on sys.path.

The code contains a compatibility fallback:
- from .ai_provider_policy import ...;
- except ImportError: from ai_provider_policy import ....

When imported as src.ai_engine, the relative import is the intended path and resolves to src.ai_provider_policy. When imported as top-level ai_engine, the relative import lacks package context and the absolute fallback may resolve only if src is a search root.

If both module names are imported in one process, Python may create two module objects from the same source file under distinct sys.modules keys. The parser must not equate src.ai_engine and ai_engine merely because they share a path.

### 4.2 Same module spelling, multiple possible paths

A module name may map to:
- a module file;
- a package __init__.py;
- a namespace package portion;
- a module supplied by a different sys.path root;
- a virtual/custom finder.

The static resolver reports all candidates within its known path set and marks runtime-dependent candidates unresolved. It must not select the first candidate as though it were the runtime import winner.

### 4.3 Known MindLoom import spellings

| Import spelling | Candidate path / context | Status |
|---|---|---|
| src.ai_engine | src/ai_engine.py | exact local target |
| ai_engine | src/ai_engine.py only if src is a search root | SEARCH_PATH_DEPENDENT |
| src.engines.global_core | src/engines/global_core.py | exact local target; namespace package candidate |
| engines.global_core | src/engines/global_core.py only if src is a search root | SEARCH_PATH_DEPENDENT; no such spelling observed in known production imports |
| api.index | api/index.py | exact local target; namespace package candidate |
| scripts.audit_engine_dependencies | scripts/audit_engine_dependencies.py | exact local target; namespace package candidate |
| tests.test_engine_dependency_audit | tests/test_engine_dependency_audit.py | exact local target; regular tests package |
| ai_provider_policy | root ai_provider_policy.py not found; src/ai_provider_policy.py exists | fallback depends on src being a search root |

## 5. Search-path evidence from source and deployment configuration

### 5.1 Existing runtime audit script

scripts/audit_engine_dependencies.py lines 15–17:
- derives ROOT from the script location;
- inserts the repository root at sys.path[0] if absent;
- imports src.engines.capability_catalog, src.engines.global_core and src.engines.library_readiness.

This is a runtime-backed audit script. It imports application modules and constructs GlobalCore later in the script. It is not a safe static parser and must not be reused as EX18's parser.

The script inserts repository root, not the src directory. It therefore does not establish that the bare ai_provider_policy fallback resolves in this execution context.

### 5.2 Render entrypoint

render.yaml specifies:
- build: pip install -r requirements.txt;
- start: uvicorn api.index:app --host 0.0.0.0 --port $PORT.

This identifies the configured module spelling api.index. It does not prove the external Render service currently uses that manifest or that the live runtime's sys.path is identical.

### 5.3 Vercel entrypoint

vercel.json identifies api/index.py as the Python function and rewrites /api/* to that function. This is a separate packaging/entrypoint context from Render's uvicorn api.index:app command.

### 5.4 Test import context

tests/test_engine_dependency_audit.py imports scripts.audit_engine_dependencies. tests/__init__.py exists, while scripts/__init__.py does not. Under Python 3.12, scripts can be a namespace-package candidate when repository root is on sys.path.

## 6. Import graph identity rules

Each module graph node must include:
- repository commit/tree;
- source path;
- blob SHA;
- candidate module name;
- package context;
- source-root assumption;
- package kind (regular, namespace candidate, unknown);
- execution context (API, CLI/script, test, CI);
- evidence level and resolution status.

Each edge must include:
- importing module identity;
- import spelling and AST node span;
- import kind (Import, ImportFrom, dynamic call, bounded dynamic set);
- lexical scope and control-flow;
- candidate target path/module identity;
- search-path assumption;
- alias/binding details;
- unresolved reason.

Do not collapse:
- same file path under different module names;
- same module name under different roots;
- relative and absolute fallback imports;
- dynamic import calls and normal import statements;
- test-only imports and production imports.

## 7. Import cycles versus proof-graph cycles

Python module import cycles are not automatically invalid. During import, modules can be partially initialized; some cycles succeed and others fail depending on which names are accessed and execution order.

Therefore:
- record import graph strongly connected components (SCCs);
- do not label every import cycle as fatal;
- flag cycles with cross-module top-level symbol access as higher risk only when statically proven;
- keep dynamic import edges separate;
- never break a cycle by arbitrary ordering;
- distinguish module-import SCCs from the PR0 evidence-dependency DAG.

The proof-dependency graph must remain acyclic for deterministic report generation. The source import graph may contain cycles and is analyzed as source evidence.

## 8. Duplicate identity and ambiguity findings

- MOD001 — one source path has multiple candidate module names under known search roots.
- MOD002 — one module name maps to multiple candidate source paths.
- MOD003 — same blob/path loaded under distinct module identities is possible.
- MOD004 — absolute import fallback depends on an unproven search root.
- MOD005 — namespace package candidate lacks complete tree evidence.
- MOD006 — package initializer execution is a runtime side effect and is not evaluated.
- MOD007 — local module target is outside the known manifest.
- MOD008 — same basename exists under multiple packages and is ambiguous without full module name.
- MOD009 — test/tooling module imported into production path.
- MOD010 — runtime audit helper imports/instantiates application modules and is forbidden as a static parser entrypoint.

## 9. Required adversarial fixtures

| ID | Scenario | Expected outcome |
|---|---|---|
| M01 | src.ai_engine imported with repository root on sys.path | candidate identity src.ai_engine |
| M02 | same src/ai_engine.py imported as ai_engine with src root on sys.path | MOD001; distinct identity candidate |
| M03 | both spellings appear in one source set | no automatic module merge |
| M04 | engines.global_core and src.engines.global_core both appear | distinct candidate identities; search-root proof required |
| M05 | same module name found as module file and package initializer | MOD002 ambiguous |
| M06 | src.engines has no __init__.py | namespace candidate, not invalid package |
| M07 | api has no __init__.py | namespace candidate |
| M08 | scripts.audit_engine_dependencies imported by a test | test→tooling edge |
| M09 | runtime audit script inserts repository root | root search-path evidence only |
| M10 | runtime audit script imports GlobalCore | mark as runtime-backed tool, never parser |
| M11 | relative import in package and absolute fallback in except | two records, conditional fallback relation |
| M12 | root fallback file absent but src file exists | search-path dependent, no automatic alias |
| M13 | module import cycle A→B→A | SCC diagnostic, not automatic failure |
| M14 | evidence proof graph cycle | report integrity failure |
| M15 | namespace package has multiple possible portions | unresolved until full tree/search roots |
| M16 | package __init__.py has import side effects | record source only; never execute |

## 10. Current known-path closure

| Category | Paths |
|---|---:|
| Batch 335 known closure | 89 |
| tests/__init__.py | 1 |
| **Current known closure** | **90** |
| Python files | 69 |
| Non-Python files | 21 |

This remains a known-path import closure. It is not the complete repository path inventory.

## 11. Current status and authorization

- Package identities and candidate namespace-package paths have been recorded.
- Same-file/multiple-module-name ambiguity is formalized; no runtime module aliases are silently merged.
- Render and Vercel entrypoint spellings are separated.
- Existing audit script sys.path mutation and runtime imports are recorded; it is not a safe parser.
- Known closure is 90 paths / 69 Python / 21 non-Python.
- Full Git tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 12. Next batch

**Batch 337 — PR0 Import Graph Cycle, Duplicate-Name and Unresolved-Edge Reconciliation Across the Known Source Closure.**

- Build the complete known-path module-name candidate table from the 90 paths.
- Reconcile all source import spellings, including test/tooling imports and dynamic factory targets.
- Detect potential duplicate module identities and ambiguous target paths.
- Compute import-graph SCCs and distinguish valid source cycles from evidence-DAG cycles.
- Define unresolved-edge reporting and the full-tree closure gate.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
