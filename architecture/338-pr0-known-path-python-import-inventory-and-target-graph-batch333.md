# PR0 Known-Path Python Import Inventory, Import-Target Graph and Test-Source Role Reconciliation — Batch 333

**Document ID:** MINDLOOM-ARCH-338  
**Research batch:** 333  
**Status:** PARTIAL — 67 known Python paths inspected; repository-wide import closure not established  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned source commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 268, 321–323, 335–337

---

## 1. Executive result

A known-path import inventory was carried out from the 73-path evidence union in Batch 332.

- 56 of the 73 known paths are Python files: 25 subject engines, 7 shared/global/API files, 6 supplementary engine/API runtime files, 17 test modules and scripts/audit_engine_dependencies.py.
- All 56 known Python files were fetched at the pinned commit and screened for import/import-from statements and dynamic-import indicators.
- The observed local import graph exposed 12 additional Python source targets outside the 73-path set. All 12 were fetched at the same pinned commit and their blob SHAs recorded below.
- The known-path source/import closure therefore now contains **85 unique known paths**, including **68 known Python files** and 17 previously known non-Python paths.
- This is a source-derived dependency closure from the inspected files, not a complete Git-tree manifest. EX18 remains PARTIAL because unenumerated files and dynamic import behavior cannot be ruled out.

No module was imported, no application function was executed, and no tests were run. This was a source-text inspection pass, not a production parser run or complete AST extraction.

## 2. Scope and provenance

The 55 Python files are the Python subset of the 73 documented paths:
- 25 subject engine modules;
- 6 shared/global/router/validator modules;
- api/index.py;
- 5 supplementary src/engines runtime modules;
- src/api_rate_limit.py;
- 17 test modules (9 critical + 8 supplementary).

The exact source identities for the original 55 are held in Documents 268, 321, 322 and 335. Every file in this batch was fetched using the immutable commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.

The two files newly recovered in Batch 331 are included in the 55-file set:
- tests/test_engine_regression_200.py — 274753439b426dd227dc758f7b29ca58cb1c562c;
- tests/test_engine_metamorphic_properties.py — 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa.

## 3. Twelve additional local import targets discovered and fetched

| Path | Blob SHA | Lines | Observed reason for inclusion |
|---|---|---:|---|
| src/engines/symbolic_math_executor.py | 6cba8ffed963c5134c9d8c03b8c9e17ea94d87ac | 108 | Mathematics engine and input-contract tests |
| src/engines/python_static_analysis.py | cc71b626f86024f83e3b505a447641d3a74f903f | 190 | Computer Science engine |
| src/engines/safe_math_executor.py | c275d6f0c2dd99cac64f2d49cca0ed4ccb8600b0 | 62 | EngineRegistry and OutputValidator |
| src/engines/graph_lesson.py | 0c1d71ee0215b7ec10c6439358c74de4de6a14a8 | 115 | EngineRegistry global graph tool |
| src/engines/rag_knowledge_base.py | 744791a46bfcf80e1b333f552cb4c5c62e4240d0 | 335 | SourceGroundedSubjectEngine and RAG tests |
| src/ai_engine.py | 3a77db24a5e464266b0c238ceb90d012ef24f27c | 818 | API entrypoint |
| src/ai_provider_policy.py | b30acc372e7a9094c8e826375998c442a94bb404 | 92 | AIEngine and API policy |
| src/engines/diagnostic_reasoning.py | 4852f99014d0ecf422eabf151a2ae021f9e74aef | 68 | API response-evidence diagnostics |
| src/engines/voice_engine.py | ada0c44d7062641706e5cf52d28359a551a91105 | 623 | API voice-job and synthesis route |
| src/engines/rag_reasoning.py | 0c24d09b40212fdd2689e6f60ffc0cd6d4856055 | 67 | RAG knowledge-base tests |
| src/engines/graph_spec.py | 7c322402c12a6594478deed1413ca51a67626f49 | 87 | graph_lesson and AIEngine |
| src/engines/response_contract.py | fa51287d18982a70a72bdbc2f3c1a789729036ab | 102 | AIEngine response validation |

These are newly identified source-scope paths, not evidence that the full repository has only 85 relevant paths.

## 4. Observed internal import edges

### 4.1 Subject engines

The subject engines use two recurring construction patterns:
- direct engines import CapabilitySpec from demand_driven_subject_engine and inherit SourceGroundedSubjectEngine;
- shared-registration engines import SourceGroundedSubjectEngine and register_discipline_capabilities from cross_discipline_capabilities.

Additional internal edges observed:
- Mathematics → symbolic_math_executor;
- Computer Science → python_static_analysis;
- shared engine registration helper → demand_driven_subject_engine.

The 11 shared-subject engine modules use the shared registration helper. This is an import edge and registration relationship, not proof that any engine has been instantiated.

### 4.2 Shared execution and lesson graph

Observed edges:
- engine_registry → safe_math_executor, symbolic_math_executor, graph_lesson;
- output_validator → safe_math_executor;
- graph_lesson → graph_spec;
- source_grounded_subject_engine → rag_knowledge_base;
- rag_reasoning → rag_knowledge_base.

### 4.3 API and orchestration

Observed edges:
- api/index.py → ai_engine, ai_provider_policy, diagnostic_reasoning, api_rate_limit, execution_orchestrator, global_core, library_readiness, question_router, task_planner and voice_engine;
- capability_catalog → engine_registry and global_core;
- task_planner → capability_catalog;
- execution_orchestrator → engine_registry, output_validator, task_planner, capability_catalog and global_core;
- ai_engine → ai_provider_policy, graph_spec and response_contract.

AIEngine has a relative/absolute import fallback for ai_provider_policy. These are two syntactic import statements but one intended local module identity; the resolver must preserve both source records and then link them to the same candidate target only where package context proves the equivalence.

### 4.4 Test imports and role separation

The 17 known test modules import production modules to exercise them. Those imports are test-to-production dependency edges, not evidence that production modules should import tests.

Examples:
- test_subject_engine_capability_matrix → GlobalCore;
- test_cross_discipline_capabilities → GlobalCore;
- test_engine_regression_200 → GlobalCore;
- test_engine_metamorphic_properties → GlobalCore;
- test_subject_engine_batch → multiple subject engines and GlobalCore;
- test_vercel_api → api.index;
- test_rag_knowledge_base → rag_knowledge_base and rag_reasoning;
- test_engine_input_contracts → symbolic_math_executor.

The two recovered test files are static source templates/method definitions. The parser must not import either test module to discover dynamically installed methods.

## 5. Dynamic and scope-local import findings

A line-based source screen identified these relevant examples:

| Source | Line(s) | Construct | Static interpretation |
|---|---:|---|---|
| src/engines/global_core.py | 61 | __import__(f"src.engines.{module_name}", ...) | Dynamic module target; do not resolve from the f-string |
| src/engines/statistics_engine.py | 120, 184, 316 | from scipy import stats inside functions | Lazy/scope-local import statements |
| src/engines/statistics_engine.py | 149, 445 | __import__("scipy").__version__ | Dynamic builtin call with a literal target argument; keep separate from Import nodes |
| src/engines/chemistry_engine.py | 10–11, 77, 122, 143 | RDKit, SymPy, ChemPy and Cantera imports inside handler functions | Scope-local optional/scientific imports; no dependency readiness implied |
| src/engines/english_engine.py | 14 | import spacy inside a method | Scope-local optional import |
| src/engines/engine_registry.py | 99, 103, 107 | safe math, symbolic math and graph lesson imports inside registry builder | Lazy/local imports |
| src/engines/source_grounded_subject_engine.py | 250 | RAGKnowledgeBase import inside a method | Lazy/local import |
| src/engines/output_validator.py | 145 | SafeMathExecutor import inside validation path | Lazy/local import |
| src/engines/execution_orchestrator.py | 19, 127 | capability catalog and GlobalCore imports inside methods | Lazy/local imports |
| src/engines/voice_engine.py | 39, 46, 80–81, 138–139, 224, 303–304, 425 | edge_tts, lameenc, miniaudio, Piper and Google GenAI imports | Optional/lazy voice dependencies |
| src/engines/rag_knowledge_base.py | 77–78, 93–95 | pypdf, io, python-docx and zipfile imports in file-ingestion paths | Scope-local document dependencies |

A line-based scan is not a complete AST import inventory. The next parser specification must preserve each import's lexical scope and control-flow ancestry, including imports under try/except and optional-dependency guards.

## 6. Encoding discovery: UTF-8 BOM

Two newly fetched source blobs begin with U+FEFF before the first import:
- src/engines/graph_lesson.py, blob SHA 0c1d71ee0215b7ec10c6439358c74de4de6a14a8;
- src/engines/graph_spec.py, blob SHA 7c322402c12a6594478deed1413ca51a67626f49.

The first decoded line is a BOM followed by import, not an ordinary leading indentation character.

Parser requirement:
- acquire raw bytes first;
- use Python tokenize.detect_encoding (or an equally precise encoding-cookie/BOM detector);
- decode according to the detected source encoding;
- preserve raw-byte digest and original byte offsets;
- do not strip BOM silently without recording the encoding decision;
- map AST/token character columns back to raw-byte offsets correctly;
- include UTF-8 BOM and coding-cookie fixtures in the future parser corpus.

A naive UTF-8 decode followed by ast.parse may treat U+FEFF as an unexpected source character. The parser must use a source-encoding-aware decode path.

## 7. String payload versus executable syntax

tests/test_cross_discipline_capabilities.py contains a learner-input security payload string containing text resembling __import__('os').system('whoami').

That text is inside a string literal, not an executable Import node or Call node in the test module's own AST. A candidate detector must not scan raw text and misclassify arbitrary string payloads as actual imports or code execution.

Required distinction:
- AST Import / ImportFrom nodes are import statements;
- AST Call nodes whose callee is __import__ are dynamic-import call candidates;
- string constants containing source-like text remain data;
- a test may deliberately pass dangerous source text to an input validator without executing it.

This is an important false-positive guard for the parser's import and security inventory.

## 8. Third-party dependency observations

The source import screen identifies optional/lazy packages, including:
- chemistry: rdkit, sympy, chempy, cantera;
- statistics: scipy;
- language: spacy;
- graph/visual math: numpy, sympy;
- voice: edge_tts, lameenc, miniaudio, piper_tts, google.genai;
- document ingestion: pypdf, python-docx;
- AI provider: groq, python-dotenv.

These are source import references only. They do not establish:
- that packages are in the active dependency lock;
- that package versions are pinned;
- that native wheels import successfully on Render;
- that a capability is enabled;
- that a dependency is safe or licensed for the intended use;
- that an import is eager rather than lazy without scope analysis.

Dependency readiness remains a separate evidence track.

## 9. EX18 import inventory model

Each import record must include:
- source snapshot and blob SHA;
- source path and raw byte span;
- AST node type (Import or ImportFrom);
- lexical scope ID;
- control-flow ancestry;
- module/name/alias values;
- relative import level;
- import-time versus scope-local placement;
- optional/guarded status;
- target resolution state;
- target path/blob SHA when resolved;
- dynamic-import finding, if applicable;
- source role (production, test, tooling);
- parser/grammar version.

Target states:
- LOCAL_TARGET_RESOLVED;
- EXTERNAL_STANDARD_LIBRARY;
- EXTERNAL_THIRD_PARTY;
- RELATIVE_TARGET_UNRESOLVED;
- LOCAL_TARGET_OUTSIDE_KNOWN_MANIFEST;
- DYNAMIC_TARGET;
- STAR_IMPORT_UNRESOLVED;
- STRING_DATA_NOT_IMPORT;
- NOT_AN_IMPORT.

No imported module is loaded to determine target identity.

## 10. Remaining gaps

- The full recursive Git tree remains unavailable.
- The 67 known Python paths are not proven to be every Python file in the repository.
- Some source imports may be conditional or dynamic beyond the patterns found in this manual pass.
- Full import statement reconstruction for multi-line imports requires AST parsing, not line regex.
- Relative import resolution depends on package and namespace-package context from the full tree.
- External dependency version/license/readiness evidence is outside EX18.
- The complete test-source set remains unknown.

## 11. Current status and authorization

- 55 Python files from the 73-path evidence union were screened in Batch 333; scripts/audit_engine_dependencies.py was fetched and inspected in Batch 336, bringing the known Python set to 56.
- 12 additional local import targets were fetched and SHA-bound.
- Known-path import closure now contains 85 paths / 68 Python files / 17 previously known non-Python paths.
- Two BOM-prefixed source files were identified.
- Dynamic import, lazy import, test-code-string and optional-dependency distinctions were recorded.
- This is manual source-text evidence, not a completed AST import parser.
- EX18 remains PARTIAL because the full tree is not available.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 12. Next batch

**Batch 334 — PR0 Import AST Grammar, Encoding-Safe Source Decoding and Local-Target Resolution Rules.**

- Define the exact AST grammar for Import/ImportFrom and dynamic import call candidates.
- Specify source decoding using encoding cookies/BOM and byte-offset preservation.
- Formalize relative-import and namespace-package target resolution.
- Define optional-import guard/try-except scope and source-role handling.
- Add positive/negative fixtures for string payloads, literal/dynamic __import__, wildcard imports and local-target misses.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
