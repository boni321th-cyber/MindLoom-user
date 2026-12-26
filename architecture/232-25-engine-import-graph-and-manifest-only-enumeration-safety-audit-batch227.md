# 25-Engine Import-Graph and Manifest-Only Enumeration Safety Audit

**Document ID:** MINDLOOM-ARCH-IMPORT-232  
**Research batch:** 227  
**Status:** IN_RESEARCH / DRAFT — static import/source audit only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Document 231 — report-only CCM schema and digest protocol.

## 1. Executive decision

The static import audit supports using the existing manifest-only/catalogue path for report-only enumeration of all 25 subject engines without importing optional scientific packages or executing handlers.

Evidence:
- all 25 subject engine modules inspected import only Python standard-library modules and MindLoom internal modules at module scope;
- all 25 engine classes inherit SourceGroundedSubjectEngine;
- SourceGroundedSubjectEngine constructor declares retrieval capabilities and initializes in-memory state but does not import RAGKnowledgeBase;
- RAGKnowledgeBase is imported only inside _search_knowledge, after a capability handler is invoked;
- RDKit, SymPy and SciPy are imported inside specific Chemistry/Statistics handler functions, not at engine module import;
- Python static analysis uses stdlib ast;
- cross_discipline_capabilities uses stdlib modules only;
- EngineRegistry builds closures whose optional helper imports occur only when a handler executes;
- capability_catalog obtains declarations from GlobalCore.capability_manifest and returns declarations_only without loading handlers.

Therefore, the first report-only CCM inventory may call capability_catalog(subject, include_shared=False) for each of the 25 subjects and capability_catalog("general") once for the three shared callables, provided it also uses an import-guard test and verifies the GlobalCore handler cache remains empty.

Do not import QuestionRouter to inspect its policy constants: its module imports AIEngine/provider-facing code. Parse its literal policy assignments from source or use a later approved import-safe policy export.

## 2. Audited 25 subject modules

| Subject module | Top-level imports | Optional/heavy imports at module scope | Manifest constructor safety |
|---|---|---|---|
| astronomy_engine.py | math, typing, CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| bangla_engine.py | re, CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| biology_engine.py | CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| chemistry_engine.py | typing, math, CapabilitySpec, SourceGroundedSubjectEngine | none observed; RDKit/SymPy are handler-local | safe |
| economics_engine.py | typing, math, CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| electronics_engine.py | math, CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| english_engine.py | re, CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| geography_engine.py | math, typing, CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| ict_engine.py | ast, itertools, re, typing, CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| mathematics_engine.py | typing, CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| music_engine.py | math, CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| physics_engine.py | math, typing, CapabilitySpec, SourceGroundedSubjectEngine | none observed | safe |
| statistics_engine.py | math, statistics, typing, CapabilitySpec, SourceGroundedSubjectEngine | none observed; SciPy imported inside one-sample test handler | safe |
| history_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |
| computer_science_engine.py | CapabilitySpec, python_static_analysis, SourceGroundedSubjectEngine | python_static_analysis imports stdlib ast only | safe |
| business_management_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |
| accounting_finance_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |
| psychology_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |
| sociology_anthropology_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |
| political_science_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |
| philosophy_ethics_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |
| law_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |
| engineering_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |
| health_sports_science_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |
| arts_design_engine.py | SourceGroundedSubjectEngine, cross_discipline_capabilities | none observed | safe |

This is a static source import inventory, not a fresh isolated runtime test. "Safe" means no optional package import was found in the inspected module-level import statements and constructors inspected; the generator must still prove the property in a clean subprocess.

## 3. Shared base and registry audit

### 3.1 DemandDrivenSubjectEngine
Imports dataclasses, Enum, RLock and typing. CapabilitySpec and lifecycle declarations are lightweight. The engine's execute path invokes a loader only when a capability is executed. The manifest path returns declarations and does not invoke the loader.

### 3.2 SourceGroundedSubjectEngine
Imports hashlib, re, datetime, threading and typing plus DemandDrivenSubjectEngine. Constructor:
- calls base constructor;
- stores reviewer authorizer;
- creates an in-memory passage dictionary and lock;
- declares domain_query and knowledge_search with lambda loaders pointing to _search_knowledge.

It does not import RAGKnowledgeBase in the constructor. The RAG import occurs inside _search_knowledge after execution.

### 3.3 cross_discipline_capabilities
Top-level imports are math, re, Counter/defaultdict, date and typing. It builds callable registration maps; no RDKit/SciPy/Cantera/Pandas/NumPy import was found at module scope.

### 3.4 python_static_analysis
Imports stdlib ast and typing. It parses submitted code only when the handler is invoked; module import is lightweight.

### 3.5 EngineRegistry
EngineRegistry stores callables. build_default_registry defines safe_arithmetic, symbolic_math and graph functions with imports inside each function. Creating the registry constructs closure objects but does not import SafeMathExecutor, SymbolicMathExecutor or graph helpers until execution.

## 4. Safe report enumeration path

Recommended read-only call sequence after owner approval:

1. For each canonical subject ID from GlobalCore.subjects, call capability_catalog(subject, include_shared=False).
2. Record catalogue rows and manifest_hash as the source's current declaration digest, not as the report digest.
3. Call capability_catalog("general", include_shared=True) once to obtain shared callable declarations; deduplicate by shared-qualified ID.
4. Parse GlobalCore._ALIASES or its AST literal mapping to include the 19 aliases. Do not invent aliases from display labels.
5. Parse QuestionRouter._ENGINE_CONTRACTS and _ALLOWED_SUBJECTS from source AST because importing QuestionRouter imports AIEngine/provider-facing code.
6. Parse EngineOutputValidator policy from source AST or import only after proving it has no provider/optional side effects.
7. Record all schema fields as not_typed where current catalog reports field_types=not_declared.
8. Mark last_run_status=unknown unless exact-commit CI evidence is provided.
9. Generate deterministic JCS digest and output report only as a local/CI artifact.

Important: calling capability_catalog once per subject returns shared rows by default. Use include_shared=False for all 25 subject calls to avoid 25 duplicate copies of each shared callable, then include shared rows exactly once.

## 5. Import guard and side-effect acceptance tests

The generator must be tested in a fresh subprocess with a clean import state.

### 5.1 Forbidden module set
At minimum, assert the generator does not import:
- rdkit;
- scipy;
- sympy;
- cantera;
- numpy;
- pandas;
- torch;
- transformers;
- sentence_transformers;
- cv2;
- matplotlib;
- plotly;
- pypdf;
- docx;
- any TTS/provider SDK.

Expand this set from the current requirements and import graph; do not assume the list is exhaustive.

### 5.2 Allowed imports
Python standard library and the lightweight internal declaration modules:
- src.engines.global_core;
- src.engines.demand_driven_subject_engine;
- src.engines.source_grounded_subject_engine;
- src.engines.cross_discipline_capabilities;
- src.engines.python_static_analysis;
- src.engines.engine_registry;
- src.engines.capability_catalog.

QuestionRouter should be parsed statically in the first report-only generator to avoid importing AIEngine and provider-facing modules.

### 5.3 State invariants
Before and after report generation:
- GlobalCore._instances is empty on the enumeration instance;
- no capability loader was called;
- no handler call counter changed;
- no RAGKnowledgeBase file/database was opened;
- no network request occurred;
- no environment variable or provider secret was read;
- no optional package appeared in sys.modules;
- same source commit yields identical report_digest.

The test should instrument import hooks and handler counters in a dedicated subprocess. A normal test runner may already have imported optional libraries and is not sufficient to prove a clean import path.

## 6. Important catalogue caveats

The current capability_catalog:
- returns status=declarations_only;
- creates typed-looking objects with required field names only;
- marks field_types=not_declared and subject output type=not_declared;
- labels execution current_target=in_process, resource_profile=unmeasured and timeout_policy=not_enforced;
- uses json.dumps(sort_keys=True) for its manifest hash, not RFC 8785 JCS;
- includes both domain_query and knowledge_search as separate rows;
- does not expose alias metadata or registration origin.

The report must preserve these exact facts. Do not reinterpret its manifest_hash as a cross-language JCS digest or a production-ready CCM digest.

## 7. Residual risks

- Engine constructors may gain module-level imports in future. Import-guard CI must remain a regression gate.
- A future registration function may execute dynamic code; static parser must mark unknown constructs unresolved.
- A capability's optional import may move to module scope unnoticed; import guards catch this only if clean-subprocess tests run.
- The report may include stale test evidence; last_run_status must remain unknown without exact-commit workflow metadata.
- Private source constants may be used temporarily for report-only inventory; document this dependency and remove it when public import-safe metadata surfaces are approved.

## 8. Acceptance criteria

- All 25 modules are covered by an import map.
- No optional heavy package is imported during manifest enumeration.
- No capability handler is executed.
- GlobalCore runtime cache remains empty.
- RAG and database storage remain untouched.
- Shared callable declarations appear exactly once.
- Inherited retrieval declarations are marked as inherited.
- Router policy is parsed without importing AIEngine.
- Validator policy is represented without inventing semantic coverage.
- Catalogue declarations_only and untyped schema caveats remain explicit.
- JCS digest is independent of Python dict insertion order.
- Import guard passes in a fresh subprocess before report generation is accepted.

## 9. Status and next work

- Static import inventory: inspected for all 25 engine modules and shared base/registry.
- Optional import finding: no optional scientific package found at module scope in the inspected engine modules.
- Manifest-only path: source evidence supports it being lightweight, but clean-subprocess import guard has not been run.
- Report generator: not created.
- Report artifact: not generated.
- No source, test, dependency, CI, API, database, migration, merge or deployment changed.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 228 — define the clean-subprocess import-guard and report determinism test specification, including forbidden-import registry, handler-call instrumentation, filesystem/network isolation, and exact-commit CI evidence binding. No code changes before owner approval.
