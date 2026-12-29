# D-01 Registry Static Declaration Format, Model Symbol Resolution and Lazy-Import Safety — Batch 388

**Document ID:** MINDLOOM-ARCH-393  
**Research batch:** 388  
**Status:** IN_RESEARCH / DRAFT — static declaration and import-boundary design; no registry/model code created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 386–392  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The current codebase already has a useful lazy-import foundation:
- GlobalCore imports only standard-library modules at module load and resolves one subject engine through a fixed source-owned module map.
- EngineRegistry imports only dataclasses/typing; global handlers import safe arithmetic, symbolic math and graph modules inside the handler call.
- cross_discipline_capabilities imports only standard-library math/re/date/collections/typing.
- the 25 subject engine modules inspected have lightweight top-level imports; scientific packages are generally imported inside handlers.
- statistics_engine imports SciPy inside test/distribution handlers.
- chemistry_engine imports RDKit, ChemPy, SymPy and Cantera inside handler functions.
- graph_lesson and graph_spec import NumPy and SymPy at module load, but the registry loads graph_lesson only inside the graph handler.
- symbolic_math_executor imports SymPy at module load, but EngineRegistry imports it inside the symbolic handler.

The new contract/model registry must preserve this behavior. It must not import graph, chemistry, statistics or other scientific handler modules merely to display a catalogue or generate JSON Schema.

## 2. Source evidence: current top-level import boundary

### 2.1 Core declaration and registration modules

| Module | Top-level imports observed | Import-boundary assessment |
|---|---|---|
| src/engines/global_core.py | functools, threading, typing | lightweight; subject module import is deferred to fixed factory |
| src/engines/demand_driven_subject_engine.py | dataclasses, enum, threading, typing | lightweight |
| src/engines/source_grounded_subject_engine.py | hashlib, re, datetime, threading, typing | lightweight; RAG import occurs inside query handler |
| src/engines/engine_registry.py | dataclasses, typing | lightweight; all three global tool imports are inside handlers |
| src/engines/cross_discipline_capabilities.py | math, re, collections, datetime.date, typing | standard library only |
| src/engines/capability_catalog.py | copy, functools, hashlib, json, typing, GlobalCore, EngineRegistry | no scientific package import in its own top-level imports |
| src/engines/question_router.py | json, re | lightweight |
| src/engines/output_validator.py | math, typing | lightweight |
| src/engines/execution_orchestrator.py | typing and light registry/planner/validator modules | no scientific package import in top-level imports |

### 2.2 Subject engine module imports

All 25 engine modules were checked for column-zero imports in the pinned source snapshot.

- Astronomy, Bangla, Biology, Chemistry, Economics, Electronics, English, Geography, ICT, Mathematics, Music, Physics and Statistics import standard-library modules plus the common engine base.
- History, Business Management, Accounting & Finance, Psychology, Sociology & Anthropology, Political Science, Philosophy & Ethics, Law, Engineering, Health & Sports Science and Arts & Design import the common base and shared registration helper.
- Computer Science imports python_static_analysis at module load; that module itself imports ast and typing only and does not import/execute learner code.
- No inspected subject engine module imports SciPy, NumPy, SymPy, RDKit, ChemPy, Cantera, Astropy, GeoPandas, pandas, scikit-learn or a model provider at module load.

This is a static import-statement audit of the current source, not a runtime measurement. Import hooks, transitive imports and optional-package availability must be checked by future isolated tests.

### 2.3 Heavy modules that must remain behind execution boundaries

| Module | Top-level heavy imports | Current intended loading point |
|---|---|---|
| src/engines/graph_lesson.py | NumPy, SymPy, SymPy parser, graph_spec | EngineRegistry graph handler invocation |
| src/engines/graph_spec.py | NumPy, SymPy, SymPy parser | graph_lesson import during graph execution |
| src/engines/symbolic_math_executor.py | SymPy | EngineRegistry symbolic handler invocation |
| chemistry handler dependencies | RDKit, ChemPy, Cantera, SymPy | inside molecule/reaction/equilibrium handler paths |
| statistics handler dependencies | SciPy | inside probability/hypothesis/one-sample test paths |
| shared RAG store | RAGKnowledgeBase and its DB/client dependencies | inside _search_knowledge query handler |

The graph modules are especially important: importing graph_lesson for a catalogue or schema-only request would eagerly import NumPy and SymPy. It must not be imported by the registry declaration layer.

## 3. Declaration ownership: one row per executable identity

The 111 contract identities originate from three existing declaration owners:

| Owner | Current source | Identity rows | Registry rule |
|---|---|---:|---|
| inherited base | SourceGroundedSubjectEngine CapabilitySpec declarations | 50 | two subject-scoped rows per subject |
| direct subject | 27 direct CapabilitySpec declarations across 14 engines | 27 | one row per subject/capability |
| shared subject | 31 rows in register_discipline_capabilities | 31 | one row per subject/capability registration |
| global tools | three EngineCapability definitions | 3 | global scope, no subject |
| **Total** | | **111** | no duplicate parallel inventory |

Do not introduce a fourth handwritten list that duplicates all 111 identities. Extend the existing declaration owners with typed contract metadata after D-01 approval, then compose a registry snapshot from those declaration records.

### 3.1 CapabilitySpec extension design

The current CapabilitySpec contains capability_id, description, loader, required_fields and version.

Future approved metadata may include:
- input_model_ref;
- output_model_ref;
- semantic_validator_ref;
- route_disposition;
- resource_profile_ref;
- verification_policy_ref;
- display_policy_ref;
- compatibility_adapter_ref.

The handler loader remains lazy. The contract declaration must not call the loader to inspect handler signatures or infer fields.

### 3.2 Shared registration format

The current 31 shared registrations are literal tuples in a shared capabilities dictionary. A future approved declaration format should replace positional tuple ambiguity with a frozen typed declaration record, or extend the tuple only after a reviewed migration.

The shared registration declaration must bind:
- subject scope;
- capability ID;
- handler symbol reference;
- required field names;
- input/output model refs;
- semantic validator and policy refs;
- version.

The same handler function may serve multiple subjects, but the contract identity remains subject-scoped. Do not deduplicate the 31 identity rows merely because they point to shared code.

### 3.3 Global EngineCapability extension

Current EngineCapability stores name/version/description/subjects/input_fields/output_fields/handler. Future contract metadata adds input/output model refs and policy refs. Its handler remains a static callable created by build_default_registry; schema/catalogue loading must not invoke it.

## 4. Static model symbol registry

### 4.1 Approved symbol map

Use a code-owned mapping from stable model_ref IDs to model class objects. The model_ref string in a contract record is an identifier, not an arbitrary Python import path.

Example conceptual entries:
- base.knowledge_query.input.v1 → KnowledgeQueryInputV1
- base.knowledge_retrieval.output.v1 → KnowledgeRetrievalOutputV1
- statistics.descriptive_statistics.input.v1 → DescriptiveStatisticsInputV1
- statistics.descriptive_statistics.output.v1 → DescriptiveStatisticsOutputV1
- global.safe_arithmetic.input.v1 → SafeArithmeticInputV1
- global.safe_arithmetic.output.v1 → SafeArithmeticOutputV1

These are illustrative names only. Final refs must match approved model declarations.

### 4.2 Resolution requirements

- A model_ref must exist in the static symbol map.
- A model_ref cannot contain user-supplied module paths or symbols.
- No importlib import from payload/catalogue/database text.
- No getattr on arbitrary modules based on a request string.
- No eval/exec or dynamic model generation from LLM-produced schema.
- Duplicate model_ref keys are fatal.
- Two refs may point to the same class only after exact structural/semantic equivalence review.
- The resolver returns the class object and its generated schema digest; it does not instantiate a handler or subject engine.
- Schema generation uses only the Pydantic model class and lightweight standard-library types.

### 4.3 Eager vs lazy model resolution

Two safe options are possible after approval:

**Option A — eager lightweight model import**
- import all schema modules from a static import list at process startup;
- construct a mapping of 111 refs to class objects;
- fail startup if any model symbol is missing or duplicate;
- only Pydantic and standard-library modules are allowed in schema modules.

**Option B — static lazy resolver**
- mapping values are code-owned resolver callables;
- each callable imports one statically named schema class;
- module path and symbol are hardcoded in reviewed source, never supplied by data;
- each schema module must pass the no-heavy-import audit;
- resolution result is cached by model_ref + schema digest.

Option A is simpler and easier to audit. Option B can reduce startup work but increases resolver complexity. Do not use dynamic string import as a third option.

## 5. Schema package purity contract

Model modules may import:
- Pydantic BaseModel/Field/ConfigDict/TypeAdapter;
- typing and typing_extensions;
- standard-library math, re, datetime, decimal, enum, uuid and collections types;
- lightweight shared model primitives from the schema package.

Model modules must not import:
- engine handlers or subject engine modules;
- GlobalCore, EngineRegistry or QuestionRouter;
- graph_lesson, graph_spec, symbolic_math_executor or safe_math_executor;
- RDKit, ChemPy, Cantera, SciPy, NumPy, pandas, Astropy, GeoPandas, scikit-learn or other scientific runtime packages;
- provider SDKs, database clients, RAG modules, network clients or secret loaders;
- frontend or UI modules.

Pydantic field validators and serializers must be deterministic, side-effect free and bounded. They must not access network, files, databases, model providers, environment secrets or wall-clock state.

Do not store SymPy expressions, NumPy arrays, RDKit molecule objects, Cantera solution objects or SciPy distribution objects inside Pydantic input/output models. Contract values should be JSON-compatible primitives and bounded nested records.

## 6. Registry/catalogue loading path

The safe target path is:

1. Import the static contract declaration package.
2. Import lightweight Pydantic model classes or resolve them through the static map.
3. Validate the 111 identity declarations and all refs.
4. Generate/cache validation and serialization JSON Schema.
5. Build immutable registry snapshot and digest.
6. Project the capability catalogue from the snapshot.
7. Answer catalogue/manifest requests without importing a handler module or scientific dependency.
8. Only after a validated execution request, invoke the subject/global handler loader.

The catalogue must not:
- call a handler;
- import graph_lesson or graph_spec;
- import RDKit/ChemPy/Cantera/SciPy/NumPy/SymPy;
- instantiate every subject engine at once;
- inspect handler function signatures by executing imports;
- dynamically construct models from handler payloads.

The existing capability_catalog currently constructs one selected subject engine to read its manifest and builds the three global declarations without calling their handlers. This remains a lightweight import path only if all subject modules keep their current top-level dependency discipline.

## 7. Build-time and runtime import safety checks

### 7.1 Static import graph

At build time, traverse the import graph rooted at:
- contract registry package;
- model schema package;
- capability catalogue;
- GlobalCore declaration path;
- EngineRegistry declaration path.

Fail if a schema/catalogue path imports a forbidden scientific, provider, database, RAG or graph module. Use explicit allowlist exceptions only when justified and source-reviewed.

### 7.2 Isolated interpreter test

In a fresh interpreter:
1. import contract registry;
2. resolve all 111 model refs;
3. generate validation and serialization schemas;
4. build the capability catalogue for each of 25 subjects;
5. list all three global tools;
6. assert no handler loader was invoked;
7. assert no heavy module appears in sys.modules.

The forbidden-module set for this test includes at least numpy, scipy, sympy, rdkit, chempy, cantera, astropy, geopandas, pandas and provider/database/RAG clients. The test must verify transitive imports, not only direct imports in the registry source.

### 7.3 Execution boundary test

For one representative capability per dependency family:
- before handler invocation, confirm the heavy module is absent;
- after invoking the specific capability, confirm only the required package family is loaded;
- ensure unrelated scientific packages remain absent;
- verify failed/blocked capability routes do not import the package;
- verify the registry and catalogue remain usable after handler execution without mutating the contract snapshot.

This is a lazy-import test, not a claim that package loading is safe or that execution is resource-bounded.

### 7.4 Import-time and memory evidence

Measure separately:
- cold import of contract registry;
- resolution of all 111 model refs;
- generation of all schemas;
- catalogue request for one subject;
- catalogue request for all 25 subjects in separate calls;
- first execution of each heavy dependency family.

Record Python version, OS, package lock, process RSS, wall time and imported module set. Do not use synthetic measurements or report unmeasured resource profiles.

## 8. Circular dependency and architecture rules

- Schema modules import no engines.
- Engine declaration modules may refer to model_ref IDs as strings but must not import the contract registry.
- Contract registry may import engine declaration metadata only through approved static declarations; it must not import handler implementations.
- Handler modules may use validated plain dict payloads at the current V0 boundary; future V1 handler adapters receive normalized model dumps.
- Output models must not import their handler module.
- Semantic validators are in a lightweight validation package and do not import heavy numerical packages unless a separate oracle execution boundary explicitly requires it.
- The capability catalogue is a projection of the registry, never the owner of another independent contract list.
- No model registry may be imported from frontend/serverless API module code in a way that imports all scientific dependencies.

## 9. Acceptance gates

- [ ] All 111 identity rows originate from the four declaration categories in Section 3.
- [ ] No fourth handwritten identity list is introduced.
- [ ] All model refs resolve from a code-owned symbol map.
- [ ] No request/database/LLM value can choose an import path or class symbol.
- [ ] Model modules import only approved lightweight dependencies.
- [ ] Registry and catalogue import paths do not load heavy scientific modules.
- [ ] All 25 subject modules preserve lazy dependency loading.
- [ ] Global tool handlers remain lazy.
- [ ] Schema generation never imports or invokes handlers.
- [ ] Registry generation does not instantiate all subject engines.
- [ ] Static import graph and isolated interpreter checks pass.
- [ ] Cold import/schema generation resource measurements are captured.
- [ ] Any heavy import is tied to one approved capability execution.
- [ ] A model/schema import failure makes that contract unavailable; it does not fall back to an untyped dict.

## 10. Status and next batch

D-01 remains PENDING. The current source import audit confirms a lightweight declaration path is feasible, but the graph modules and symbolic executor must remain lazy. Computer Science's static analyzer is a standard-library-only import and does not execute learner code. No registry code, model code, tests, dependencies, API, database, migration, PR, merge or deployment changed.

**Next Batch 389 — D-01 Static Declaration Source-of-Truth Mapping and 111-Identity Build-Time Reconciliation Algorithm.**

- Map the 50 inherited, 27 direct, 31 shared and three global declarations to the canonical record without duplicate lists.
- Specify build-time extraction/reconciliation of CapabilitySpec, shared registration and EngineCapability metadata.
- Define duplicate/missing/extra identity findings and model-ref ownership checks.
- Separate static declaration proof from runtime manifest smoke checks.
- Documentation-only; no parser or registry implementation created.


## Correction — full API import path (discovered in Batch 398)

The Batch 388 audit correctly found lightweight top-level imports in all 25 subject engine modules and the core declaration modules, but it missed the API-to-AIEngine import edge.

- api/index.py imports AIEngine at module load.
- src/ai_engine.py imports src.engines.graph_spec._clean at module load.
- src/engines/graph_spec.py imports NumPy and SymPy at module load.

Therefore the full API process may import NumPy and SymPy during cold startup, before a graph capability executes. The earlier conclusion that graph_spec is behind handler execution applies only to the EngineRegistry graph handler path, not the full API import graph. The required correction is to move graph sanitization to a lightweight parser module or lazy-load it only for graph steps, then verify in an isolated cold-start process.

This does not invalidate the source audit showing that the 25 subject engine modules and core registry declaration modules have lightweight top-level imports.
