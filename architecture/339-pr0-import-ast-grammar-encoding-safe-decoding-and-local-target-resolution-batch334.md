# PR0 Import AST Grammar, Encoding-Safe Source Decoding and Local-Target Resolution Rules — Batch 334

**Document ID:** MINDLOOM-ARCH-339  
**Research batch:** 334  
**Status:** IN_RESEARCH / DRAFT — static import grammar and resolution policy  
**Pinned source:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 323, 328, 337 and 338

---

## 1. Executive result

This batch formalizes the EX18 import parser boundary.

The parser must treat three different source constructs separately:
1. AST import statements: Import and ImportFrom;
2. runtime dynamic-import calls: __import__, importlib.import_module and proven aliases;
3. string data that merely contains source-like text.

The parser must decode original source bytes using Python's encoding detection rules before AST parsing. Two source files in the pinned repository begin with a UTF-8 BOM. Python's tokenizer detects a BOM and returns utf-8-sig; a conflicting encoding cookie is a syntax error. AST source columns are UTF-8 byte offsets, not Unicode character counts.

Local target resolution is a static path-mapping exercise over a pinned path manifest. It must not call importlib, import modules, execute package initializers, or infer that a module exists because the runtime import system might find it through sys.path, zip files, custom finders or namespace-package portions.

## 2. Source evidence and new package path

Batch 333 found two BOM-prefixed modules:
- src/engines/graph_lesson.py — 0c1d71ee0215b7ec10c6439358c74de4de6a14a8;
- src/engines/graph_spec.py — 7c322402c12a6594478deed1413ca51a67626f49.

This batch also checked package initializer paths at the pinned commit:
- src/__init__.py exists, blob SHA ff4fcd729a1a20955a3dae84b377c28571117751, content is a one-line package comment.
- src/engines/__init__.py was not found at that exact path.
- api/__init__.py was not found at that exact path.
- ai_provider_policy.py at repository root was not found.
- graph_spec.py and response_contract.py at repository root were not found; their known local paths are under src/engines.

Adding src/__init__.py expands the known-path import closure from Batch 333 to **86 known paths / 68 known Python files / 18 non-Python paths**. This remains a partial source closure, not a full Git-tree manifest.

Python 3.12 supports namespace packages without __init__.py; namespace packages may also be nested beneath regular packages. Therefore the absence of src/engines/__init__.py or api/__init__.py is not, by itself, proof that imports cannot work. Exact resolution still depends on the complete path tree and import search context.

## 3. Source byte acquisition and encoding detection

### 3.1 Required pipeline

1. Fetch the exact Git blob bytes.
2. Compute and store the raw-byte digest before decoding.
3. Preserve the original bytes unchanged.
4. Pass a byte-line reader to tokenize.detect_encoding.
5. Record the detected encoding and any encoding-cookie/BOM decision.
6. Decode with that encoding (for a BOM, utf-8-sig).
7. Parse the decoded text with the pinned CPython 3.12.16 AST grammar.
8. Preserve syntax errors and source spans as findings; never rewrite the source bytes.

The Python 3.12 tokenize documentation specifies that detect_encoding examines at most the first two lines, detects a UTF-8 BOM or PEP 263 encoding cookie, returns utf-8-sig when a BOM is found, and raises SyntaxError if a BOM and cookie disagree. PEP 263 specifies the UTF-8 signature handling.

### 3.2 BOM offset mapping

For a UTF-8 BOM file:
- raw bytes begin EF BB BF;
- decoding as utf-8-sig removes the BOM from the decoded text;
- AST positions are then relative to the decoded source text the parser receives;
- when mapping AST positions back to raw-file byte offsets, account for the three-byte BOM prefix.

Do not apply a blanket +3 offset rule to non-BOM or non-UTF-8 files. The byte-offset mapper must use the actual detected encoding and a verified mapping from decoded source positions to raw bytes.

### 3.3 AST columns

The Python 3.12 AST contract defines col_offset/end_col_offset as UTF-8 byte offsets because the parser uses UTF-8 internally. They are not Unicode code-point indices.

Required:
- keep line numbers 1-based;
- preserve AST UTF-8 byte columns;
- map decoded UTF-8 offsets to raw file offsets using the source encoding receipt;
- test non-ASCII text before an import on the same line;
- test a BOM-prefixed first-line import;
- do not slice a decoded Python string using a byte offset as though it were a character index.

### 3.4 Encoding failure

If encoding detection, decoding or AST parsing fails:
- preserve raw blob identity and digest;
- emit an encoding/parse finding with exact source path;
- do not substitute UTF-8 silently;
- do not strip unknown bytes;
- mark all import extraction for that file NOT_EVALUATED;
- keep overall EX18 PARTIAL or FAILED according to the source integrity/parse failure policy.

## 4. AST import grammar

Python 3.12's AST represents imports as:
- Import(names): one or more alias nodes for import statements;
- ImportFrom(module, names, level): from-import statements, with module possibly None and level representing leading relative dots;
- alias(name, asname): imported name and optional alias.

### 4.1 Import

Example syntax:
- import os
- import os.path
- import os, sys
- import numpy as np

Extraction record:
- node_kind = Import;
- alias_count;
- each alias.name;
- each alias.asname;
- source span;
- scope and control-flow ancestry.

Each alias is one import binding record, but all aliases retain the common statement node identity.

### 4.2 ImportFrom

Example syntax:
- from package.module import value
- from package.module import value as alias
- from .module import value
- from . import module
- from ..sibling import helper
- from package import *

Extraction record:
- node_kind = ImportFrom;
- module (raw module string without leading dots, or null);
- level (0 for absolute import);
- each alias.name and alias.asname;
- star_import boolean;
- source span;
- package context and scope.

For relative imports, module=None is valid for forms such as from . import module. Never replace a null module with an empty string and lose the distinction.

### 4.3 Multi-line statements

The AST represents a multi-line parenthesized import as one ImportFrom node with its complete alias list. Do not reconstruct it by collecting only the first textual line.

The line-based import screen in Batch 333 was a locator pass only. EX18 implementation must use AST nodes and complete alias arrays.

## 5. Scope and control-flow classification

Every import statement is assigned:
- module scope;
- class scope;
- function/async-function scope;
- lambda/comprehension scope only if an import node can occur within a valid statement context;
- parent scope ID;
- full control-flow ancestry.

Control-flow labels include:
- unconditional module/class/function body;
- if/elif/else;
- try body;
- except handler;
- finally;
- with/async with;
- for/async-for/while;
- match/case.

Special cases:
- import inside try/except ImportError is an optional/fallback candidate, not proof the dependency is always available;
- import under TYPE_CHECKING is type-check-only source evidence;
- function-local import is lazy/scope-local;
- class-body import is executed when the class body is evaluated at runtime, but the static parser never evaluates it;
- an import in a branch is not promoted to an unconditional dependency.

The parser records syntactic placement. It does not prove whether a branch executes.

## 6. Dynamic import candidate grammar

The import system can be invoked by import statements, importlib.import_module and built-in __import__. The latter two are Call expressions, not Import/ImportFrom nodes.

### 6.1 Supported detector forms

- Call(func=Name("__import__"), ...);
- Call(func=Attribute(value=Name("importlib"), attr="import_module"), ...);
- Call(func=Name("import_module"), ...) only if a unique supported import binding proves the alias;
- explicit importlib alias forms only when a bounded alias resolver proves the imported module/function.

### 6.2 Target classifications

| Argument form | Classification |
|---|---|
| first positional argument is literal string | DYNAMIC_IMPORT_LITERAL_TARGET |
| first positional argument is f-string | DYNAMIC_IMPORT_COMPUTED_TARGET |
| concatenation, format call or variable | DYNAMIC_IMPORT_UNRESOLVED |
| missing/keyword-only module argument outside supported grammar | DYNAMIC_IMPORT_UNSUPPORTED |
| function name shadowed or aliased ambiguously | DYNAMIC_IMPORT_CALLEE_UNRESOLVED |

A literal string argument is only a target hint. The call still has runtime import semantics and must not be collapsed into an Import node. For __import__, fromlist/level/globals/locals arguments can affect behavior and remain explicit in the record.

### 6.3 Known MindLoom cases

- global_core.py line 61 uses __import__ with an f-string module path. Classify as DYNAMIC_IMPORT_COMPUTED_TARGET; never evaluate the f-string.
- statistics_engine.py lines 149 and 445 use __import__("scipy") to read a version. Classify as DYNAMIC_IMPORT_LITERAL_TARGET, not a regular Import node.
- The string payload in test_cross_discipline_capabilities.py containing __import__('os').system('whoami') is data, not a Call node. It must not produce a dynamic-import finding.

## 7. Local module target resolution

### 7.1 Path mapping

For the repository's known source roots, examples include:
- src.ai_engine → src/ai_engine.py;
- src.engines.global_core → src/engines/global_core.py;
- api.index → api/index.py.

These are static candidate mappings. They do not import the module or run its package initializer.

### 7.2 Package initializer and namespace handling

- src/__init__.py exists and establishes a regular src package.
- src/engines/__init__.py is absent at the pinned path; Python 3.12 namespace-package rules may permit src.engines as a namespace subpackage.
- api/__init__.py is absent at the pinned path; api may be a namespace package if its parent search location is available.
- Namespace packages can have multiple portions and can be virtual; a partial repository tree cannot prove all portions or runtime search paths.

The static report must use:
- REGULAR_PACKAGE when an __init__.py path is found;
- NAMESPACE_PACKAGE_CANDIDATE when a directory path is known and no __init__.py is found in the complete pinned tree;
- PACKAGE_KIND_UNRESOLVED when the complete tree is unavailable.

Since the complete tree is still unavailable, do not upgrade src.engines or api from candidate to proven namespace-package status.

### 7.3 Candidate path resolution rules

For absolute module name M:
1. split M into components;
2. map the module path under approved source roots;
3. test exact module file candidate (M path + .py);
4. test package initializer candidate (M path + /__init__.py);
5. if neither is found in the complete tree, mark target missing;
6. if only the partial known-path set is available, mark LOCAL_TARGET_OUTSIDE_KNOWN_MANIFEST rather than MISSING;
7. if both file and package candidates exist, mark AMBIGUOUS_LOCAL_TARGET.

For relative imports:
1. derive the current package context from source path and package markers;
2. apply ImportFrom.level to ascend the package hierarchy;
3. append ImportFrom.module when present;
4. resolve the resulting module path against the pinned complete tree;
5. preserve imported alias names as separate symbol references;
6. if package context or tree completeness is unknown, mark RELATIVE_TARGET_UNRESOLVED.

### 7.4 Imported symbol is not automatically a submodule

For from package import name:
- resolve package as the import target;
- preserve name as an imported symbol;
- do not assume name maps to package/name.py;
- a package initializer may export the name, a submodule may provide it, or runtime attribute behavior may define it.

A static path parser can establish the package path candidate. Symbol-level export resolution is a separate, bounded analysis.

### 7.5 MindLoom absolute fallback

src/ai_engine.py uses:
- from .ai_provider_policy import ... inside a try block;
- from ai_provider_policy import ... inside except ImportError for direct-module compatibility.

The relative import resolves syntactically from the src package context to src.ai_provider_policy. A repository-root ai_provider_policy.py was not found at the pinned path. The absolute fallback may depend on sys.path including the src directory; do not map it to src.ai_provider_policy without explicit path/runtime-context evidence.

## 8. Standard-library and third-party classification

Do not use importlib.util.find_spec or importlib.metadata as part of the static parser; those may consult runtime import machinery or environment state.

Use a version-pinned Python 3.12.16 standard-library name inventory as a static data input. If a module name is not in that inventory and no local path matches:
- classify as EXTERNAL_UNCLASSIFIED initially;
- use the dependency manifest and explicit package-name mapping to classify THIRD_PARTY;
- preserve import-name versus distribution-name differences (for example, import names do not always equal package distribution names);
- never infer installed/readiness state from a source import.

Optional/lazy import does not prove that the dependency is installed, licensed, compatible or enabled.

## 9. Finding codes

- IMP001 — source encoding detection failed.
- IMP002 — BOM and encoding cookie conflict.
- IMP003 — source decoding failed.
- IMP004 — AST parse failed.
- IMP005 — unsupported AST import node or malformed alias record.
- IMP006 — relative import package context unresolved.
- IMP007 — local import target outside known manifest.
- IMP008 — multiple local target candidates.
- IMP009 — star import unresolved.
- IMP010 — imported symbol export cannot be proven.
- IMP011 — dynamic import with computed target.
- IMP012 — dynamic import callee binding unresolved.
- IMP013 — optional/fallback import under try/except.
- IMP014 — TYPE_CHECKING-only import.
- IMP015 — string data resembles import/call syntax but is not executable AST.
- IMP016 — source span cannot be mapped to raw-byte offset.
- IMP017 — import target resolution depends on runtime sys.path/custom finder.
- IMP018 — namespace package status unproven because full tree is unavailable.

## 10. Required fixture catalogue

| ID | Source pattern | Expected result |
|---|---|---|
| I01 | import os, sys | one Import node, two aliases |
| I02 | import numpy as np | alias and binding preserved |
| I03 | from pkg.mod import value as alias | ImportFrom + alias record |
| I04 | from . import module | module=null, level=1 |
| I05 | from ..sibling import helper | module and level=2 |
| I06 | from pkg import * | star import unresolved |
| I07 | parenthesized multi-line from import | one node, complete alias list |
| I08 | import inside function | scope-local import |
| I09 | import under try/except ImportError | optional/fallback candidate |
| I10 | import under TYPE_CHECKING | type-only candidate |
| I11 | __import__("scipy") | literal dynamic target, not Import |
| I12 | __import__(f"src.engines.{name}") | computed dynamic target |
| I13 | importlib.import_module(name) | unresolved dynamic target |
| I14 | aliased import_module call with proven alias | dynamic call linked to alias |
| I15 | ambiguous/shadowed import_module name | callee unresolved |
| I16 | string constant containing "__import__('os')" | data only; no import finding |
| I17 | UTF-8 BOM before import | utf-8-sig decode and byte mapping |
| I18 | BOM + conflicting encoding cookie | IMP002 |
| I19 | non-ASCII comment before same-line import | UTF-8 byte-column mapping |
| I20 | namespace subpackage without __init__.py | candidate only until complete tree |
| I21 | from package import name | package path and symbol separated |
| I22 | absolute fallback target missing at repository root | IMP017 or local target outside known manifest |
| I23 | two candidate paths for one module | IMP008 |
| I24 | malformed source with unclosed import parentheses | IMP004; file import inventory NOT_EVALUATED |

Fixtures are specifications only. No fixture files or tests are created in this batch.

## 11. Acceptance gates

- [ ] All source blobs are hashed before decode.
- [ ] tokenize.detect_encoding behavior is covered by BOM/cookie tests.
- [ ] UTF-8 BOM and source-cookie conflicts are distinguished.
- [ ] AST Import/ImportFrom records include every alias.
- [ ] ImportFrom.module=null and level are preserved.
- [ ] Imports are classified by lexical scope and control-flow.
- [ ] Dynamic import calls remain separate from Import nodes.
- [ ] String payloads do not create false import findings.
- [ ] Relative imports require proven package context.
- [ ] Namespace-package candidates are not promoted without complete tree evidence.
- [ ] Local import targets are resolved only from pinned paths.
- [ ] Standard-library/third-party classification uses pinned static metadata.
- [ ] AST UTF-8 byte columns map to original raw-byte offsets.
- [ ] No import, module initialization, package initializer or application function is executed.
- [ ] EX18 remains PARTIAL while the complete Git tree is unavailable.

## 12. Current status and authorization

- Import AST grammar and static target-resolution rules are defined.
- Encoding-safe source acquisition is specified for the two known BOM-prefixed files.
- src/__init__.py was fetched; known-path closure is now 86 paths / 69 Python files / 17 non-Python paths.
- src/engines/__init__.py, api/__init__.py and repository-root ai_provider_policy.py were not found at their exact pinned paths; package/runtime implications remain bounded and unresolved where required.
- No parser, tests, fixtures, workflow, dependency, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 13. Next batch

**Batch 335 — PR0 Import-Target Resolution Audit, Package-Root Assumptions and Known-Path Closure Reconciliation.**

- Reconcile all observed import edges against the 86 known paths.
- Resolve project-root versus src-root import fallback ambiguity without executing imports.
- Identify unresolved local module names and package initializer assumptions.
- Reconcile the Python 3.12 standard-library inventory and third-party import names with requirements.txt.
- Update the EX18 evidence ledger while keeping full-tree status PARTIAL.
- Documentation-only; no parser, tests, fixtures, workflow, dependency, source, database, merge or deployment changes.
