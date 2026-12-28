# PR0 Candidate Discovery Grammar and Broad AST Sweep: Preventing Silent Omission — Batch 276

**Document ID:** MINDLOOM-ARCH-281  
**Research batch:** 276  
**Status:** IN_RESEARCH / DRAFT — candidate-discovery specification; no parser or tests created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 271, 274, 275 and 280

---

## 1. Executive result

The exact extractor grammar from Batch 274 is intentionally narrow. That is safe only if a broader discovery pass detects relevant source constructs that do not match the supported patterns.

PR0 must therefore use a two-pass architecture:

1. **Broad candidate sweep:** walk every AST node in every manifest source file, build a scope index, and surface every structurally relevant assignment, call, class/function definition, branch, loop, import, mutation and test execution candidate.
2. **Exact extractor pass:** apply EX01–EX18 only to the candidate ledger. Each candidate receives a terminal classification and a source locator.

The broad sweep is not a semantic Python analyzer. It is a completeness guard over a bounded set of declaration/routing/validation/test patterns. It must not execute source, resolve arbitrary runtime behavior or claim to understand all Python.

## 2. Two-pass architecture

### Pass A — Full AST inventory and candidate discovery

For each hash-verified source blob:
- parse with canonical CPython 3.12.16;
- traverse every AST node in deterministic field order;
- count node types and record source spans;
- construct lexical scope boundaries;
- identify assignments, definitions, imports, calls, control-flow, mutation and test candidates;
- assign detector rule IDs;
- record relevant unknown syntax and dynamic alias hints;
- sort candidate ledger deterministically.

### Pass B — Exact extractor resolution

- receive candidate IDs, not raw file paths selected by ad hoc scanning;
- run only the exact EX01–EX18 grammar;
- classify each candidate R0–R5, EXCLUDED_WITH_REASON or NOT_A_CANDIDATE;
- preserve candidate→record relationships;
- never delete a candidate after a failed match;
- emit unresolved findings for unsupported forms;
- reconcile candidate and resolved counts.

If Pass A fails or does not classify a candidate, Pass B cannot emit COMPLETE.

## 3. Deterministic AST traversal

Do not rely on ast.walk ordering as a canonical ordering contract.

Recommended traversal:
- start at Module;
- inspect fields in the order defined by the pinned Python 3.12 AST node contract;
- process child nodes in deterministic field/list order;
- maintain an explicit parent/scope/control-flow stack;
- record every node's type and source span where available;
- sort final candidate records by normalized path, start byte offset, end byte offset, extractor ID and detector rule ID.

The full node-type histogram is an environment diagnostic. It is not a claim that every AST node has a domain meaning.

## 4. Candidate detector rules

### 4.1 Declaration/registration candidates

| Detector | Candidate trigger | Expected extractor |
|---|---|---|
| CD001 | Call callee terminal name CapabilitySpec | EX03/EX04/EX05 |
| CD002 | Call callee terminal name declare_capability | EX03/EX04/EX05 |
| CD003 | Call callee terminal name EngineCapability | EX06 |
| CD004 | Call callee terminal name register_discipline_capabilities | EX04 |
| CD005 | Call callee terminal name register | EX06 |
| CD006 | Assignment target _ENGINE_MODULES | EX01 |
| CD007 | Assignment target _CORE_ENGINE_FACTORIES | EX01 |
| CD008 | Assignment target _ALIASES | EX02 |
| CD009 | Assignment target _GLOBAL_AI_SUBJECTS | EX02 |
| CD010 | Assignment target capabilities in shared registration function | EX04 |
| CD011 | Assignment target definitions in build_default_registry | EX06 |

### 4.2 Router/validator/API candidates

| Detector | Candidate trigger | Expected extractor |
|---|---|---|
| CD020 | Assignment target _ENGINE_CONTRACTS | EX07 |
| CD021 | Assignment target _ALLOWED_SUBJECTS | EX08 |
| CD022 | Assignment target _SUBJECT_ENGINE_CAPABILITIES | EX09 |
| CD023 | Compare with left Name capability and Eq operator | EX10 |
| CD024 | Class LessonRequest and assignment subject | EX11 |
| CD025 | IfExp with test Name subject and In comparator | EX12 |

### 4.3 Test execution/template candidates

| Detector | Candidate trigger | Expected extractor |
|---|---|---|
| CD030 | Call terminal method route or execute in test scope | EX13 |
| CD031 | Call terminal method execute/run_tool/fail_tool in known test class | EX13/EX15 |
| CD032 | Assignment target cases in a recognized test method | EX13 |
| CD033 | Call _register inside a top-level regression loop | EX14 |
| CD034 | Test method name matching test_* in test module | EX15/EX16/EX17 |
| CD035 | Skip/skipIf/skipUnless markers around optional test | EX17 |
| CD036 | Literal test source/capability string in a recognized test case | EX13–EX17 only with execution-context proof |

### 4.4 Mutation and dynamic-behavior hints

| Detector | Candidate trigger | Response |
|---|---|---|
| CD040 | Call .update/.add/.discard/.pop on a tracked declaration map/set | mutation hint; affected extractor unresolved |
| CD041 | AugAssign to tracked declaration variable | mutation candidate |
| CD042 | Delete tracked declaration name/key | mutation candidate |
| CD043 | getattr/globals/locals/setattr/delattr/importlib.import_module/__import__ near relevant symbol | dynamic resolution hint |
| CD044 | Assignment aliases a tracked constructor/helper/capability map | alias binding candidate; unsupported unless explicit rule |
| CD045 | Global/nonlocal declaration for tracked name | scope resolution blocker |
| CD046 | Relevant registration under If/Try/With/Match or unknown loop | conditional registration candidate |
| CD047 | Decorator on relevant class/function | decorator semantics hint |
| CD048 | Dynamic import or wildcard import in a relevant source scope | import resolution blocker |

A hint is not automatically a false positive or a record. It must be classified and either linked to a candidate or closed with an explicit reason.

**Detector registry count clarification (Batch 329):** the defined IDs are CD001–CD011 (11), CD020–CD025 (6), CD030–CD036 (7), and CD040–CD048 (9), for **33 defined detector rules**. Gaps CD012–CD019, CD026–CD029 and CD037–CD039 are reserved, not implicit rules.

## 5. Scope tree and symbol binding

### 5.1 Scope nodes

Build explicit scopes for:
- module;
- class;
- function/async function;
- lambda;
- comprehension.

Each scope has:
- stable scope ID;
- parent scope ID;
- source span;
- scope kind;
- bound names;
- imports/aliases;
- definitions;
- mutation events;
- control-flow ancestry.

### 5.2 Binding events

Record, in source order:
- FunctionDef/AsyncFunctionDef/ClassDef;
- Import/ImportFrom;
- Assign/AnnAssign/AugAssign;
- NamedExpr;
- parameters;
- for/async-for targets;
- with optional variables;
- exception handler names;
- comprehension targets;
- global/nonlocal declarations;
- delete statements.

Do not attempt complete Python compiler scope analysis. The scope model exists to prevent false symbol resolution in the supported grammar.

### 5.3 Shadowing policy

- The nearest lexical binding wins only where the supported scope rule is explicit.
- If a known constructor/helper name is rebound in a relevant scope, mark the candidate ambiguous.
- If the same top-level name is assigned more than once, record every binding and classify the final mapping unresolved unless the extractor has a specific safe rule.
- A Name that refers to a parameter or local variable is not treated as a module-level constant.
- A global or nonlocal declaration for a tracked name blocks ordinary local resolution.
- Star imports and dynamic imports never establish a resolvable symbol.
- An import alias is resolved only from the exact ImportFrom syntax and a single-level literal binding.

### 5.4 Known instance receiver

Treat a receiver as the engine instance only when:
- it is the first positional parameter of a method inside a recognized engine class;
- the class and method scope are known;
- the exact call pattern uses that same Name;
- no rebinding of the receiver occurs before the candidate.

Do not assume every variable named self is an instance receiver.

## 6. Control-flow and conditional registration detection

The candidate ledger records ancestor scopes for every registration:
- direct class __init__ body;
- exact EX04 shared registration loop;
- if/elif;
- try/except/finally;
- with/async with;
- for/while;
- match/case;
- nested function/lambda;
- comprehension.

Only exact versioned patterns are accepted:
- direct declaration in the expected constructor body;
- EX04 literal tuple loop;
- EX01 exact factory comprehension;
- EX12 exact persistence IfExp.

Any additional control-flow around a required declaration is surfaced and classified dynamic/unresolved unless an extractor rule explicitly permits it.

## 7. Assignment and mutation tracking

Tracked names:
- _ENGINE_MODULES;
- _CORE_ENGINE_FACTORIES;
- _ALIASES;
- _GLOBAL_AI_SUBJECTS;
- capabilities inside register_discipline_capabilities;
- definitions inside build_default_registry;
- _ENGINE_CONTRACTS;
- _ALLOWED_SUBJECTS;
- _SUBJECT_ENGINE_CAPABILITIES;
- LessonRequest.subject;
- cases in known test methods.

Detect:
- repeated assignments;
- augmented assignment;
- attribute/subscript assignment to tracked objects;
- mutating method calls;
- delete statements;
- aliases to tracked objects;
- return/pass-through of tracked objects to unknown functions.

A mutation after the initial literal definition prevents the parser from claiming that the initial literal is the complete runtime registry. It may still report the literal declaration as source evidence, but the runtime-effective mapping is unresolved.

## 8. Candidate deduplication and classification

One AST node may match multiple detector rules. Candidate identity is:
- source locator ID;
- extractor ID;
- candidate semantic role.

All matching detector rule IDs are attached to one candidate record. This prevents duplicate candidate counts while preserving the fact that multiple detectors observed the same node.

Every candidate must end as:
- RESOLVED_R0;
- RESOLVED_R1;
- RESOLVED_R2;
- PARTIAL_R3;
- DYNAMIC_R4;
- UNSUPPORTED_R5;
- EXCLUDED_WITH_REASON;
- NOT_A_CANDIDATE.

No candidate may disappear because an exact extractor returned no value.

## 9. Coverage matrix

The report includes a per-file/per-extractor matrix:

| Field | Meaning |
|---|---|
| file_path | Exact source manifest path |
| extractor_id | EX01–EX18 |
| candidate_count | Unique discovered candidates |
| resolved_r0 | Exact literal records |
| resolved_r1 | Exact symbol records |
| resolved_r2 | Exact pattern records |
| partial_r3 | Partially resolved candidates |
| dynamic_r4 | Dynamic candidates |
| unsupported_r5 | Unsupported syntax candidates |
| excluded | Explicitly excluded candidates |
| false_candidate | Candidate detector false positives after review |
| not_evaluated | Candidates blocked by upstream file/parser failure |
| unclassified | Must be zero for COMPLETE |

Required:
- unclassified = 0;
- not_evaluated = 0 for all required source files;
- every excluded candidate has a reason and reviewer state;
- candidate_count reconciles with the sum of terminal classifications.

## 10. New source syntax and drift response

When a source change introduces:
- new declaration call syntax;
- a new assignment alias;
- new decorator;
- new loop/conditional wrapper;
- new AST node type;
- new helper wrapper in tests;
- a new subject or capability key;

the broad sweep must emit a candidate or source-set drift finding. The exact extractor must not guess.

New syntax response:
1. preserve source bytes and AST span;
2. classify candidate;
3. identify extractor and source role;
4. mark required record PARTIAL if affected;
5. add a fixture to the future parser test corpus after manual review;
6. update extractor grammar version only after a separate review.

## 11. False-positive noise control

To prevent a flood of irrelevant findings:
- only known identifiers in the correct source manifest and relevant scope create a hard candidate;
- references outside relevant scope become HINT records;
- string constants create candidates only within recognized declaration/test structures;
- comments/docstrings are not AST candidate nodes;
- candidate detector matches are deduplicated by source locator + extractor;
- every hint is bounded and summarized;
- do not scan arbitrary user text, lesson content or generated learner payloads.

A broad detector should be broad enough to catch likely source drift, not so broad that every occurrence of a word such as route becomes a blocker.

## 12. Acceptance tests

- [ ] Every AST node is traversed exactly once per file.
- [ ] Traversal order is deterministic.
- [ ] Scope IDs and parent links are deterministic.
- [ ] Every binding event for tracked names is recorded.
- [ ] Shadowed constructor/helper names are not falsely resolved.
- [ ] Every candidate detector has positive and negative fixtures.
- [ ] Candidate IDs are stable across fresh processes.
- [ ] Multiple detectors on one node do not double-count.
- [ ] Control-flow ancestry is retained.
- [ ] Mutations of tracked maps are detected.
- [ ] Every candidate has exactly one terminal classification.
- [ ] Candidate counts reconcile with classification counts.
- [ ] Required source files cannot be marked complete when not evaluated.
- [ ] Unknown source syntax is surfaced rather than dropped.
- [ ] No application module is imported or executed.

## 13. Next batch

**Batch 277 — PR0 Scope/Binding Resolution Proofs and Interprocedural Boundary for Shared Registrations and Tests.**

- Formalize the limited symbol/binding resolver needed for EX01–EX18.
- Specify exact one-level shared-registration and test-helper forwarding proofs.
- Define mutation and alias invalidation rules.
- Prove that no unsupported interprocedural inference is silently accepted.
- Documentation-only; no parser, tests, fixtures or CI changes.
