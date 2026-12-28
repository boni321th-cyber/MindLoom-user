# PR0 Import Graph Node/Edge Canonicalization, SCC Computation Contract and Unresolved-Edge Report Schema — Batch 344

**Document ID:** MINDLOOM-ARCH-349  
**Research batch:** 344  
**Status:** IN_RESEARCH / DRAFT — graph and SCC contract; no parser or graph computation run  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 337–348

---

## 1. Executive result

This batch defines the canonical graph representation for PR0 import evidence.

The source import graph, module-identity alias graph and parser proof-dependency graph are separate graph types:
- source import graph may contain cycles;
- alias graph relates identities but must not merge them;
- proof-dependency graph must be acyclic.

The contract defines node/edge IDs, edge classes, graph projections, SCC reporting and unresolved-edge receipts. It does not claim a computed SCC result. The only current cycle statement remains the manual Batch 337 review: no confirmed direct static production import cycle was identified among the then-known edges.

The known path closure is 149 paths / 128 Python / 21 non-Python. All 128 known Python source files have been individually fetched in the prior batches, but no AST parser has been implemented or run. Full Git-tree coverage remains unavailable.

## 2. Three distinct graph types

### 2.1 Source import graph (SIG)

Represents source-level imports and possible module-load relationships.

It may contain:
- normal imports;
- relative imports;
- package/submodule bindings;
- conditional/lazy imports;
- dynamic literal imports;
- bounded dynamic target sets;
- unresolved/search-path-dependent edges;
- test/benchmark/tool imports.

Cycles in SIG are reported, not automatically rejected.

### 2.2 Module identity alias graph (MIAG)

Represents relations between different module identities and source paths.

It includes:
- same source path / different module name;
- same module name / different candidate path;
- invocation-specific module identity;
- __main__ entrypoint identity;
- package/submodule binding;
- conditional search-root alias.

MIAG edges do not merge ModuleIdentity nodes. The tests/subject_topic_benchmark.py alias risk is a known example.

### 2.3 Parser proof-dependency graph (PDG)

Represents dependencies among source receipts, scope bindings, candidates, resolved records, cross-file relationships, invariants and report sections.

PDG must be a directed acyclic graph (DAG). A PDG cycle indicates a report-model/dependency-order defect and blocks report generation.

Do not use PDG topological order to infer Python import execution order.

## 3. Canonical graph node schema

Every node includes:
- node_id;
- node_kind;
- repository;
- source_commit;
- root_tree_sha;
- canonical_key;
- source_path_id when source-backed;
- blob_sha when source-backed;
- evidence_status;
- source_role;
- package/module context;
- provenance receipt.

Node kinds:
- SOURCE_PATH;
- MODULE_IDENTITY;
- PACKAGE_IDENTITY;
- EXTERNAL_STANDARD_LIBRARY;
- EXTERNAL_THIRD_PARTY;
- DYNAMIC_TARGET_SET;
- UNRESOLVED_IMPORT_TARGET;
- TEST_MODULE;
- BENCHMARK_SCRIPT;
- TEST_SUPPORT_MODULE;
- PROOF_RECORD.

### 3.1 Deterministic node IDs

- SOURCE_PATH: commit + normalized path + blob SHA.
- MODULE_IDENTITY: SOURCE_PATH node ID + module name + invocation context + search-root profile.
- PACKAGE_IDENTITY: package name + package kind + source root + tree snapshot.
- EXTERNAL module: import name + pinned Python/runtime profile + distribution mapping receipt if known.
- DYNAMIC_TARGET_SET: source Call node ID + bounded-target proof ID.
- UNRESOLVED target: source Call/Import node ID + unresolved reason code.

Do not key a module node only by basename.

## 4. Canonical graph edge schema

Every edge includes:
- edge_id;
- graph_kind;
- source_node_id;
- target_node_id or unresolved_target_id;
- edge_kind;
- source_path;
- source_blob_sha;
- start/end line and column;
- AST node kind;
- import spelling;
- alias/asname;
- lexical scope ID;
- control-flow ancestry;
- invocation context;
- search-root assumptions;
- conditionality;
- evidence level;
- resolution reason.

### 4.1 Edge kinds

- STATIC_IMPORT;
- STATIC_FROM_IMPORT;
- RELATIVE_IMPORT;
- PACKAGE_SUBMODULE_BINDING;
- SCOPE_LOCAL_IMPORT;
- CONDITIONAL_IMPORT;
- OPTIONAL_IMPORT_FALLBACK;
- TYPE_CHECKING_IMPORT;
- DYNAMIC_IMPORT_LITERAL_TARGET;
- DYNAMIC_IMPORT_COMPUTED_TARGET;
- DYNAMIC_IMPORT_BOUNDED_TARGET_SET;
- TEST_IMPORT;
- BENCHMARK_IMPORT;
- TOOLING_IMPORT;
- SEARCH_PATH_DEPENDENT_IMPORT;
- STAR_IMPORT_UNRESOLVED;
- UNRESOLVED_IMPORT.

### 4.2 Conditionality is not a different module identity

The same target may be reached by:
- a normal module-level import;
- a try/except fallback;
- a function-local import;
- a TYPE_CHECKING branch.

These are separate edges with different execution conditions. Do not collapse them into one unconditional dependency.

## 5. Graph projections

The report must support at least these projections:

| Projection | Included edges | Purpose |
|---|---|---|
| G0_PRODUCTION_EAGER | production module-level unconditional static imports | approximate eager dependency graph |
| G1_PRODUCTION_ALL_STATIC | all production Import/ImportFrom, including function-local/conditional | full source-declared production import graph |
| G2_PRODUCTION_DYNAMIC_BOUNDED | G1 + bounded dynamic target sets | possible lazy module target graph |
| G3_TEST | test-to-production/test-support imports | test dependency graph |
| G4_BENCHMARK_TOOLING | benchmark and audit tool imports | non-production evaluation graph |
| G5_KNOWN_ALL | all resolved edges among known source paths | current partial closure |
| G6_ALIAS | module identity alias relations | duplicate identity and path ambiguity |
| G7_PROOF_DAG | parser evidence dependencies only | deterministic report dependency validation |

Every projection states its source scope and edge-inclusion policy.

## 6. SCC computation contract

### 6.1 Algorithm

Use Tarjan's or Kosaraju's strongly connected component algorithm over a deterministic adjacency representation. Both are O(V + E) and operate only on the graph records; they do not import or execute source modules.

Determinism requirements:
- sort node IDs before traversal;
- sort outgoing edges by edge_id;
- preserve parallel edges of different kinds;
- retain self-loops;
- record algorithm/version and projection ID;
- hash the ordered input node/edge set.

### 6.2 SCC report

Each SCC record includes:
- scc_id;
- projection_id;
- sorted member node IDs;
- member count;
- internal edge IDs;
- edge-kind histogram;
- conditional/dynamic/test flags;
- self_loop boolean;
- source evidence references;
- risk classification;
- reviewer status.

### 6.3 SCC classes

- SCC_SINGLETON_NO_SELF_LOOP;
- SCC_SELF_LOOP;
- SCC_MULTI_NODE_STATIC;
- SCC_MULTI_NODE_CONDITIONAL;
- SCC_DYNAMIC_POSSIBLE;
- SCC_SEARCH_PATH_DEPENDENT;
- SCC_TEST_ONLY;
- SCC_BENCHMARK_ONLY;
- SCC_UNRESOLVED_BOUNDARY.

A source import cycle is not automatically invalid. Python can successfully import some cyclic module graphs depending on import order and which names are accessed before initialization completes. The parser reports the structure and does not claim runtime success/failure.

### 6.4 Cycle risk levels

- C0 — no cycle in the selected projection;
- C1 — cycle exists only through function-local/conditional imports;
- C2 — static module-level cycle;
- C3 — cycle includes dynamic bounded edges;
- C4 — cycle depends on unresolved search-root/package behavior;
- C5 — cycle contains test/benchmark/tooling edges only.

Do not assign a runtime-failure conclusion without runtime evidence.

### 6.5 Current result

No automated SCC computation was run in this batch. Batch 337's manual known-production review found no confirmed direct static production cycle. That statement remains MANUAL_REVIEW_ONLY and cannot be promoted to SCC_VERIFIED until an actual deterministic graph input is built and processed.

## 7. Alias graph handling

Alias relations are not import edges and must not be included in the production import SCC projection by default.

Examples:
- tests.subject_topic_benchmark and subject_topic_benchmark → same source path, distinct module identity nodes;
- test_engine_dependency_audit and tests.test_engine_dependency_audit → same test path, different invocation contexts;
- __main__ and scripts.audit_engine_dependencies → same source path under different entrypoint contexts;
- src.ai_engine and ai_engine → conditional search-root alias;
- from api import index → package-submodule binding candidate to api.index.

The graph may show a shared SOURCE_PATH node referenced by multiple MODULE_IDENTITY nodes. It must not replace those identities with one merged module node.

## 8. Unresolved-edge report schema

Each unresolved edge record includes:
- unresolved_edge_id;
- source module identity;
- source path/blob SHA;
- source span;
- AST node kind and import spelling;
- import level/module/alias fields;
- target candidates;
- resolution state;
- unresolved reason code;
- lexical scope/control-flow;
- search-root/package assumptions;
- graph projections excluded from due to unresolved target;
- exact evidence needed to resolve;
- whether the edge is production/test/benchmark/tooling.

### 8.1 Reason codes

- UE001 — local target outside known manifest;
- UE002 — package context unknown;
- UE003 — namespace package tree incomplete;
- UE004 — multiple candidate module paths;
- UE005 — absolute fallback depends on sys.path;
- UE006 — dynamic computed target;
- UE007 — star import;
- UE008 — imported symbol export not proven;
- UE009 — import alias binding ambiguous;
- UE010 — source file parse/encoding failure;
- UE011 — external distribution mapping unknown;
- UE012 — dynamic import hook/custom finder not modeled;
- UE013 — path/tree scope incomplete;
- UE014 — same path/module identity alias not canonicalized.

An unresolved edge is a visible result, not a dropped edge.

## 9. Completeness metrics

- PATH_SCOPE_COVERAGE: known source paths / full-tree required source paths. Current status PARTIAL because full tree is unavailable.
- PYTHON_BLOB_COVERAGE: fetched/hash-verified Python paths / known Python paths. Current known set: 128/128.
- AST_IMPORT_COVERAGE: Python files with complete AST Import/ImportFrom extraction / known Python files. Current status 0/128 parser-extracted; only manual line screening exists.
- DYNAMIC_IMPORT_CANDIDATE_COVERAGE: candidate Call nodes found / all candidate Call nodes in full source scope. Current status not measured.
- LOCAL_TARGET_RESOLUTION: resolved local edges / all local-target edges. Current status PARTIAL.
- ALIAS_REGISTER_COVERAGE: known alias candidates classified / all candidates from full tree. Current status PARTIAL.
- SCC_COMPUTATION_COVERAGE: projections with deterministic SCC output / required projections. Current status 0; no algorithm run.
- UNRESOLVED_EDGE_CLASSIFICATION: classified unresolved edges / all discovered unresolved edges. Current status not measured.

Never confuse 128/128 known Python blobs fetched with AST import coverage or full-tree coverage.

## 10. Report completeness states

- KNOWN_PATHS_ONLY — graph built only from the 149 known paths.
- SOURCE_TEXT_SCREENED — manual/line-based import screen completed.
- AST_IMPORTS_EXTRACTED — every scoped Python source blob parsed and all import nodes classified.
- TARGET_GRAPH_PARTIAL — unresolved local/search-root/dynamic edges remain visible.
- TARGET_GRAPH_COMPLETE — full tree available and all local targets resolved or explicitly bounded/unsupported.
- SCC_MANUAL_REVIEW — reviewer inspected edges without a computed SCC algorithm.
- SCC_VERIFIED — deterministic SCC computation executed over a hash-bound projection.
- REPOSITORY_COMPLETE — requires complete pinned Git tree, all relevant Python paths, import AST coverage, alias classification and all unresolved edges accounted for.

Current status:
- KNOWN_PATHS_ONLY;
- SOURCE_TEXT_SCREENED;
- AST_IMPORTS_EXTRACTED = false;
- TARGET_GRAPH_PARTIAL;
- SCC_MANUAL_REVIEW;
- SCC_VERIFIED = false;
- REPOSITORY_COMPLETE = false.

## 11. Current known-path closure

- 149 paths;
- 128 Python files;
- 21 non-Python files;
- 63 historical CI-named test modules.

All 128 known Python files have been individually fetched in prior batches. The complete recursive Git tree is still unavailable.

## 12. Current status and authorization

- Canonical graph node/edge schemas are defined.
- Source import, alias and proof-dependency graphs are separated.
- SCC algorithm and report contracts are specified, but no SCC computation was run.
- Unresolved edges have a structured report schema and reason codes.
- Manual no-cycle review remains unverified by a graph algorithm.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 13. Next batch

**Batch 345 — PR0 Source-Import Graph Edge Ledger for the 149-Path Known Closure.**

- Build a path-by-path edge ledger from the manually inspected import statements and exact source spans.
- Separate production, test, benchmark and tooling projections.
- Record all 25 bounded GlobalCore dynamic targets and every known unresolved/search-path-dependent edge.
- Reconcile the graph ledger against the alias register and known 63 test-module manifest.
- Keep AST_IMPORTS_EXTRACTED and SCC_VERIFIED false until a parser/graph implementation is separately authorized.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
