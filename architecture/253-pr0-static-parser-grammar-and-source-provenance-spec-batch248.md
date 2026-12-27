# PR0 Static Parser Grammar and Source-Provenance Completeness Specification — Batch 248

**Document ID:** MINDLOOM-ARCH-253  
**Research batch:** 248  
**Status:** IN_RESEARCH / DRAFT — parser specification only; no parser/generator/tests executed  
**Parent:** Document 252  
**Source baseline last recorded:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

---

## 1. Purpose

Document 252 defines the exact PR0 CCM inventory and acceptance counts. This batch defines how a report-only static parser can obtain those records from Python source without importing or executing MindLoom application code.

The parser must:
- identify all 25 subject factories;
- bind the 19 aliases to canonical subjects;
- extract 27 direct and 31 discipline-shared declarations;
- represent 50 inherited retrieval registrations;
- identify the three global callable tools;
- extract 69 router policy entries and 28 allowed subject values;
- extract 19 validator allowlist entries and three shared validator branches;
- extract 55 unique direct test references;
- preserve source file SHA and AST line ranges;
- mark dynamic/unresolved source expressions explicitly.

It must never call eval, exec, compile, import application modules to evaluate expressions, execute handlers, load optional packages or perform database/network/provider operations.

## 2. Source grammar observed

### 2.1 GlobalCore subject and alias maps

File: src/engines/global_core.py.

Static patterns:
- _ENGINE_MODULES = { literal_subject: literal_module_name, ... }
- _GLOBAL_AI_SUBJECTS = (literal_subject, ...)
- _ALIASES = { literal_alias: literal_canonical_subject, ... }
- _CORE_ENGINE_FACTORIES is a dictionary comprehension over _ENGINE_MODULES and must not be evaluated by the parser.

Extraction rules:
- Parse only the three literal assignments.
- Assert exactly 25 unique canonical subject keys.
- Assert exactly 19 unique alias keys.
- Verify each alias target is one of the 25 canonical IDs or an explicitly declared global AI subject; unresolved target becomes a finding.
- Record exact assignment line ranges and source SHA.
- Do not infer aliases from other files; parse router and API allowlists separately.

### 2.2 Subject engine module constructor pattern

The 11 discipline-shared engine modules use the observed pattern:
- class constructor calls super().__init__(literal_subject_id, literal_display_name, version=literal_version);
- then calls register_discipline_capabilities(self);
- create_engine() returns a new instance of that subject engine.

The parser must:
1. associate the constructor's first positional string literal with the canonical subject ID;
2. record the exact constructor and registration-call line ranges;
3. verify exactly 11 subject modules use the shared registration function;
4. reject a dynamic first argument or nonliteral registration call as unresolved;
5. never instantiate the class.

### 2.3 Shared discipline registration grammar

File: src/engines/cross_discipline_capabilities.py.

Observed structure:
- register_discipline_capabilities(engine);
- a local capabilities dictionary keyed by 11 literal subject IDs;
- each subject maps to a list of four-element tuples:
  (capability_id, description, handler_name, required_fields_tuple);
- a loop destructures the tuple and calls engine.declare_capability(CapabilitySpec(...));
- loader is created as lambda handler=handler: handler;
- version is literal "1.0.0".

Static parser rules:
- locate the capabilities assignment inside the exact function AST;
- require a literal dictionary with unique subject keys;
- require every value to be a literal list/tuple of four-element registration tuples;
- require capability ID and description to be string literals;
- require handler to be a Name node referencing a function definition in the same module;
- require required_fields to be a tuple of string literals;
- record the lambda expression as a handler-binding expression, not as an evaluated callable;
- verify all 31 rows and 11 subject keys;
- compare each subject key with the corresponding subject module's constructor and registration call;
- detect duplicate subject:capability IDs;
- preserve handler definition and registration tuple line ranges separately.

No tuple, function, lambda or dictionary expression is executed. A changed tuple arity, computed ID, imported handler alias or dynamic registration must produce an unresolved finding.

### 2.4 Direct CapabilitySpec grammar

The 14 direct-capability modules use CapabilitySpec declarations in their engine constructors.

Expected static pattern:
- CapabilitySpec(literal_or_joined_id, description_expression, loader_expression, required_fields=..., version=...);
- declare_capability(CapabilitySpec(...)).

Allowed extraction:
- literal string ID;
- literal version;
- literal tuple/list of required field names;
- description expression source segment;
- loader expression source segment and referenced handler name where statically identifiable;
- enclosing class, constructor and subject ID.

Description strings may be f-strings using a subject/display-name variable. Preserve the f-string expression and mark the rendered description as dynamic unless the variable binding can be resolved through an explicit literal constructor argument. Do not interpolate by executing code.

Loader lambdas may close over imported optional packages or function references. Record the expression and handler binding; never call it or import its optional package.

A direct declaration is unresolved if:
- ID is computed dynamically;
- required_fields is built from a dynamic iterable;
- CapabilitySpec arguments are positional/keyword ambiguous;
- declaration is guarded by a nonliteral condition;
- loader points to a dynamic callable that cannot be statically traced;
- source parser cannot determine subject ownership.

### 2.5 Inherited retrieval declaration grammar

File: src/engines/source_grounded_subject_engine.py.

Observed declarations:
- domain_query and knowledge_search;
- each uses a literal capability ID;
- each loader is a lambda returning self._search_knowledge;
- each requires query;
- both are inherited by all 25 subject engine classes.

Static parser rule:
- extract the two declarations once as base-class templates;
- expand them into 50 subject-scoped raw registration records using the 25 literal subject factories;
- preserve inherited_from and base-class source line ranges;
- do not collapse them into one behavior unless D-02 is approved;
- report same-handler identity separately from raw registration identity.

### 2.6 Global shared EngineRegistry grammar

File: src/engines/engine_registry.py.

Observed structure:
- build_default_registry();
- local handler functions for safe arithmetic, symbolic math and graph generation;
- a literal list of three EngineCapability(...) objects;
- registration loop calls registry.register(definition).

Parser rules:
- extract exactly three literal EngineCapability entries;
- capture name/version/description/subjects/input_fields/output_fields;
- record handler name without calling it;
- preserve scope as global_shared;
- verify duplicate protection and callable existence statically only to the degree supported by source AST;
- do not import SafeMathExecutor, SymbolicMathExecutor or graph lesson dependencies.

### 2.7 QuestionRouter grammar

File: src/engines/question_router.py.

Parse exact literal assignments:
- _ENGINE_CONTRACTS nested dictionary;
- _ALLOWED_SUBJECTS set literal.

Contract grammar:
- top-level key: literal subject ID;
- nested key: literal capability ID;
- value: two-element tuple of required-field set and optional-field set;
- each field name: literal string.

Assertions:
- 25 subject blocks;
- 25 domain_query entries;
- 22 knowledge_search entries;
- 22 custom subject capability pairs;
- 69 total entries;
- 28 allowed subject values.

The parser must also detect duplicate subject/capability pairs, duplicate field names, required/optional overlap, unknown subject keys and nonliteral/dynamic contract values.

### 2.8 EngineOutputValidator grammar

File: src/engines/output_validator.py.

Parse:
- _SUBJECT_ENGINE_CAPABILITIES set literal (19 IDs);
- validate method's explicit if/elif capability == literal branches;
- separately identify shared branches for safe_arithmetic, symbolic_math and graph_engine.

Do not infer that a capability has semantic verification merely because it appears in the allowlist. The report must classify branch behavior:
- structural allowlist;
- same-formula secondary recomputation;
- parser/shape check;
- release status and display_allowed;
- unknown/blocked.

The AST parser should record line ranges for each branch. It must not attempt to understand arbitrary Python semantics; unsupported branch shapes are marked unresolved and require manual review.

### 2.9 Direct test case grammar

File: tests/test_subject_engine_capability_matrix.py.

Observed:
- method test_all_deterministic_subject_capabilities_execute;
- local cases list;
- each case is a tuple beginning with subject string, capability string and payload dictionary;
- the method loops through cases and calls GlobalCore directly.

Parser rules:
- locate only the assignment in the exact test method;
- extract the first two literal strings from each case tuple;
- require unique subject:capability pair;
- capture exact tuple line range;
- identify test method and direct execution kind;
- do not mark executed/pass;
- do not count the 12-case repeated subset as additional unique capability coverage.

Expected: 55 unique pairs, three missing direct declarations.

## 3. AST node allowlist

The static parser may interpret only a deliberately small subset of Python AST nodes.

| AST node | Permitted use |
|---|---|
| Module | source root |
| Assign / AnnAssign | named constant or local registration map |
| ClassDef / FunctionDef | scope and declaration ownership |
| Call | recognize exact known constructor/registration calls; never invoke |
| Name / Attribute | record identifiers and handler binding |
| Constant | literal string, integer, boolean, None |
| Dict / List / Tuple / Set | literal container values |
| JoinedStr / FormattedValue | preserve dynamic description template; no interpolation |
| Lambda | preserve loader expression; no execution |
| For | recognize exact shared registration loop shape; do not iterate by executing |
| If | record branch condition and literal branch only; dynamic branch is unresolved |
| keyword / arg | argument name and binding metadata |
| UnaryOp | permit only signed integer literals where needed |

Everything else is rejected or represented as unresolved:
- comprehensions;
- generators;
- arbitrary binary operations;
- function calls nested in values;
- dynamic imports;
- attribute access beyond static handler names;
- subscripting with dynamic expressions;
- eval, exec, compile;
- metaclass/decorator side effects;
- import-time code evaluation.

## 4. Parser architecture

### Stage 1 — immutable source capture
For each source file:
- fetch exact bytes from the pinned source commit;
- compute SHA-256 over bytes;
- decode UTF-8 strictly;
- record repository path and source commit;
- parse with the pinned Python 3.12 AST grammar;
- store syntax errors as parser findings.

### Stage 2 — file role classification
Classify files:
- subject factory;
- direct engine declaration;
- shared discipline registry;
- inherited retrieval base;
- global shared registry;
- router policy;
- validator policy;
- direct test inventory.

A file may have multiple roles only when the report schema explicitly supports it.

### Stage 3 — extract literal records
- parse assignments and exact call patterns;
- emit raw records with source spans;
- never normalize or merge records during extraction;
- attach raw expression text for nonliteral values.

### Stage 4 — resolve static relationships
- bind subject constructor ID to shared registration call;
- bind shared capability mapping key to subject;
- bind direct capability to enclosing engine subject;
- expand inherited retrieval rows to each subject;
- bind router and validator records to subject-qualified registration identities;
- bind direct test references to registration IDs.

### Stage 5 — validate inventory
- duplicate detection;
- unknown subjects/capabilities;
- alias collisions;
- required/optional overlap;
- missing router/validator policy;
- missing test references;
- handler-name resolution;
- raw count assertions;
- unresolved dynamic expression report.

### Stage 6 — cross-check manifest-only API
In a separately guarded subprocess, call the existing capability catalogue for each subject and compare the resulting raw declaration rows to the AST inventory. This step is not permitted until the import guard exists and has passed.

### Stage 7 — canonical report and digest
- sort record arrays by stable qualified keys;
- retain source line ranges;
- emit no guessed schema/resource/oracle values;
- canonicalize using RFC 8785 JCS;
- compute SHA-256;
- exclude generated_at from digest.

## 5. Source provenance model

Every extracted record should carry:
- repository_full_name;
- source_commit;
- source_path;
- source_file_sha256;
- start_line;
- end_line;
- AST node type;
- exact identifier;
- extraction method;
- raw source expression for unresolved fields;
- static resolution status;
- linked parent/child record IDs.

For a record derived from an inherited base class, include both:
- base declaration source span;
- subject factory source span proving inheritance/constructor mapping.

For shared discipline registrations, include:
- shared registry tuple source span;
- handler function definition span;
- subject engine constructor and registration call span.

Line numbers are evidence locators, not cryptographic identity; the source SHA and commit bind the file version.

## 6. Failure taxonomy

The parser must distinguish:
- source_not_found;
- source_sha_mismatch;
- utf8_decode_error;
- python_syntax_error;
- unexpected_ast_node;
- dynamic_subject_id;
- dynamic_capability_id;
- dynamic_required_fields;
- unresolved_handler_binding;
- duplicate_subject_capability;
- duplicate_alias;
- alias_target_unknown;
- shared_registration_subject_mismatch;
- inherited_registration_expansion_mismatch;
- router_contract_unresolved;
- validator_branch_unresolved;
- test_case_unresolved;
- manifest_ast_mismatch;
- count_assertion_failed;
- unsupported_dynamic_registration.

A parse error must never silently omit a declaration. If the parser cannot prove a record, the report must mark it unresolved and fail the PR0 acceptance gate for that category.

## 7. Security and non-execution rules

The parser must:
- operate on bytes/text and Python AST only;
- never import the target application package;
- never execute the AST or call extracted functions;
- never invoke Python object introspection on imported modules;
- never resolve handler imports by importing them;
- never inspect environment secrets;
- never open SQLite/RAG storage;
- never contact network/provider endpoints;
- never create or mutate project files;
- run under a clean subprocess with forbidden-import, filesystem-write, network and subprocess guards.

AST parsing alone is not a complete sandbox. The parser process still needs CPU, memory, wall-time and input-size limits. Repository source files are trusted project input but can still contain pathological syntax/large text.

## 8. Acceptance vectors

The static parser must be validated with non-executing fixture text covering:
1. reordered dictionary keys;
2. multiline and one-line nested dictionaries;
3. tuple/list registration records;
4. f-string description template;
5. lambda handler closure;
6. duplicate capability ID;
7. duplicate alias key;
8. unknown subject key;
9. dynamic subject ID;
10. dynamic required_fields expression;
11. wrong tuple arity in shared registry;
12. handler name without a matching function definition;
13. conditional registration;
14. nested dictionary/list in router contracts;
15. test tuple with extra metadata fields;
16. syntax error and invalid UTF-8;
17. source SHA mismatch;
18. alias/canonical name collision.

These are parser specification vectors, not test files or test pass evidence. No dummy project fixtures are to be committed; eventual parser tests should use minimal in-memory source strings with explicit expected AST findings.

## 9. Current source-specific parser findings

- The 11 shared engine modules have a consistent constructor + register_discipline_capabilities(self) pattern; the helper maps literal subject IDs to registration tuple lists.
- The helper contains exactly 31 registration tuples across 11 subject keys in the inspected source.
- The 14 direct modules declare 27 CapabilitySpec entries.
- The shared base class contributes two inherited declarations, expanded to 50 subject-scoped rows.
- EngineRegistry has three global shared callable definitions.
- Router nested map is literal and can be statically parsed without importing AIEngine.
- Validator allowlist is literal; semantic branches require separate AST classification.
- Direct test cases are literal tuples and can be extracted without executing tests.

All counts are source-inspected; no parser was run against a clean repository checkout in this batch.

## 10. Next batch

**Batch 249 — PR0 Static Parser Source-Map, Alias Collision and Manifest Parity Acceptance Matrix.**

- Build a per-file source map for all 25 engines and the shared registry, with exact path/SHA/line-range requirements.
- Define alias collision and subject-normalization invariants across GlobalCore, router, API request schema and persisted subject IDs.
- Specify manifest-vs-AST parity checks, including inherited and shared registration ownership.
- Define unresolved-record severity and fail/unknown behavior for partial inventory.
- No generator or test implementation until explicit owner approval.

## 11. Source evidence

- src/engines/global_core.py — SHA 9837baf2bacd2a62941dbc33e211a4149b9768c4
- src/engines/cross_discipline_capabilities.py — SHA b48e71213a02528628e29872dcb9fe585bd0d0ca
- src/engines/engine_registry.py — SHA 92ffa773d1ffc447bb87d98f334a791b5337991c
- src/engines/question_router.py — SHA 73ffaa5a51ca28481b00d205ad241b0b1187cf4b
- src/engines/output_validator.py — SHA 8801dbb55406bb51b5f92f52933346db778960a6
- tests/test_subject_engine_capability_matrix.py — SHA cb4f2c9dfeade61b1159cb5dc80d9a144aadb279

No parser, report, test or import guard was implemented or executed. No source, dependency, CI, API, database, migration, merge or deployment changed.
