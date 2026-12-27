# PR0 AST Extractor Grammar: Literal Resolution, Unsupported Syntax and Confidence Classification — Batch 274

**Document ID:** MINDLOOM-ARCH-279  
**Research batch:** 274  
**Status:** IN_RESEARCH / DRAFT — exact extractor grammar specification; no parser or tests created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 253, 266, 271, 273 and 276

---

## 1. Executive result

This batch turns the EX01–EX18 inventory plan into an explicit, non-executing AST grammar.

The parser may resolve only:
- literal constants and bounded literal containers;
- exact, versioned source patterns such as the GlobalCore factory comprehension;
- exact local function-name references and simple import aliases;
- exact loop-unpacking patterns over literal registration tuples;
- exact helper-forwarding patterns used by the test suite.

It must not evaluate arbitrary Python expressions. It must not call ast.literal_eval, eval, exec, compile, importlib, ast.unparse or any application function.

Every extractor returns both the observed value and its resolution method. "Confidence" is not a probability score: it is an evidence class describing how directly the source establishes the value.

## 2. Resolution/evidence classes

| Class | Name | Meaning | May support COMPLETE? |
|---|---|---|---|
| R0 | EXACT_LITERAL | Value comes directly from an approved literal AST node | Yes |
| R1 | EXACT_LOCAL_SYMBOL | Name/attribute resolves through an explicit local definition/import binding rule | Yes, if unique |
| R2 | EXACT_PATTERN | A versioned, narrowly defined comprehension/loop/helper pattern maps literal inputs to outputs without executing code | Yes, if all pattern guards pass |
| R3 | PARTIAL_STATIC | Some values resolve but one or more fields/relationships remain dynamic or missing | No for affected required record |
| R4 | DYNAMIC_UNRESOLVED | Value depends on runtime state, function call, environment or dynamic expression | No |
| R5 | UNSUPPORTED_SYNTAX | Parseable AST form is outside the approved extractor grammar | No |

These classes are not interchangeable with production assurance A0–A3. Static resolution classifies source syntax only.

## 3. Common literal grammar

### 3.1 Supported literal nodes
- ast.Constant with str, int, bool, None and bounded bytes only where explicitly allowed;
- ast.Tuple and ast.List whose elements recursively satisfy the literal grammar;
- ast.Set whose elements recursively satisfy the literal grammar and are hashable literal scalars;
- ast.Dict whose keys and values recursively satisfy the literal grammar;
- unary minus applied directly to an integer or float constant only where the schema permits the type;
- empty set constructor exactly ast.Call(func=ast.Name(id="set"), args=[], keywords=[]), only in the router's required/optional field pattern.

### 3.2 Rejected or unresolved expressions
- BinOp, BoolOp, Compare, IfExp, Lambda outside the exact handler patterns below, JoinedStr, FormattedValue, Attribute outside exact self-method binding, Subscript, Comprehension outside the exact GlobalCore factory pattern, Call outside the approved pure pattern, NamedExpr, Await, Yield, Starred, keyword expansion, dynamic import and arbitrary decorator execution.
- F-strings are never interpolated.
- No constant folding or arithmetic evaluation.
- No arbitrary ast.literal_eval.
- No dictionary/set comprehension execution.
- No arbitrary function-call resolution.

### 3.3 Bounded containers
- Every container has a maximum element count from parser configuration.
- Nested depth is bounded.
- Duplicate dict keys are a finding, not last-write-wins.
- A set's order is not semantic; serialize its extracted members in deterministic sorted order while preserving the source span and raw source order separately.
- Tuple/list order is semantic and must be preserved.

## 4. Extractor grammar registry

### EX01 — GlobalCore subject factory map

Source:
- _ENGINE_MODULES literal dict.
- _CORE_ENGINE_FACTORIES exact dict comprehension.

Supported:
1. _ENGINE_MODULES is ast.Dict with string Constant keys and string Constant values.
2. _CORE_ENGINE_FACTORIES is ast.DictComp.
3. Its key is a simple Name corresponding to the subject variable in a single generator.
4. Its value is exact call _factory(module_variable), no extra args/keywords.
5. Its generator target is a two-element tuple/list of simple Names.
6. Its iterator is exact call _ENGINE_MODULES.items() with no args/keywords.
7. The mapping is therefore derived from the literal _ENGINE_MODULES object; the parser does not invoke _factory or import modules.

Reject:
- multiple generators;
- filters/ifs;
- alternate mapping methods;
- dynamic _ENGINE_MODULES assignment;
- extra factory arguments;
- runtime mutation of the mapping.

Resolution: R0 for _ENGINE_MODULES, R2 for derived factory pairs.

### EX02 — GlobalCore aliases and global AI subjects

Supported:
- _ALIASES ast.Dict with string Constant keys and values.
- _GLOBAL_AI_SUBJECTS ast.Tuple of string Constants.
- Duplicate keys, duplicate canonical values where prohibited, alias cycles and missing targets are semantic findings.

Reject computed alias values, chained lookup expressions and aliases created by update()/merge().

Resolution: R0.

### EX03 — Direct CapabilitySpec declarations in 14 engine modules

Observed source forms include:
- self.declare_capability(CapabilitySpec(...));
- positional CapabilitySpec arguments;
- keyword loader= and required_fields=;
- direct zero-argument lambda returning a top-level handler Name;
- version supplied as a literal keyword or omitted where dataclass default applies.

Supported constructor mapping:
- capability_id: positional 0 or keyword capability_id;
- description: positional 1 or keyword description;
- loader: positional 2 or keyword loader;
- required_fields: positional 3 or keyword required_fields;
- version: keyword version or dataclass default "1.0".
- Positional and keyword duplication is a hard extractor error.
- Unknown keyword or **kwargs is unresolved.
- required_fields must be a tuple/list of string Constants.
- capability ID, description and version must be literal strings.

Supported handler bindings:
- lambda with no parameters and body exactly a top-level Name resolving to one unique FunctionDef;
- lambda with no parameters and body exactly self.<method> inside the engine class;
- keyword loader=lambda: <Name> with the same restrictions.

The parser records handler symbol identity only; it never calls the handler or inspects runtime callability.

Observed direct handler examples:
- lambda: _kepler_period;
- lambda: _sequence_analysis;
- loader=lambda: analyze_python_source.

Reject:
- lambda body Call, IfExp, Subscript or computed expression;
- default-bound lambda except the shared registration grammar EX04;
- function call in loader;
- alias to a dynamically imported handler;
- multiple definitions of the same handler symbol;
- dynamic required_fields construction.

Expected invariant: 27 direct declarations across 14 direct engine modules.

Resolution: R0 for fields; R1 for handler Name binding.

### EX04 — Shared discipline registrations

Source:
- register_discipline_capabilities(engine);
- local capabilities dictionary keyed by subject ID;
- each value is a literal list of 4-element tuples:
  (capability_id, description, handler_name, required_fields_tuple);
- a single for-loop unpacks four names and calls engine.declare_capability(CapabilitySpec(...));
- the loader is lambda handler=handler: handler.

Supported pattern:
1. capabilities is a single ast.Dict with literal string subject keys.
2. Each value is an ast.List of tuples with exactly four fields.
3. Field 0 and 1 are string Constants.
4. Field 2 is a simple Name resolving to one top-level FunctionDef in this module.
5. Field 3 is a tuple/list of string Constants.
6. The loop target is a four-name tuple matching the tuple field positions.
7. Iterator is exact capabilities.get(engine.subject_id, []) with a literal empty-list default.
8. Loop body contains the exact declare_capability(CapabilitySpec(...)) call.
9. CapabilitySpec receives the loop variables in the same positions.
10. Loader is exact lambda with one default argument handler=handler and body Name(handler).
11. Version is a literal string "1.0.0".

The parser resolves each literal registration tuple and links its handler Name to the top-level function definition. It does not execute the loop or create engine instances.

Reject:
- tuple length other than four;
- nonliteral tuple fields;
- multiple loops over the map;
- loop filters;
- reassignment of capabilities;
- handler computed by a call/attribute;
- different lambda capture semantics;
- a second registration call in the loop body;
- loop body mutation of capability fields.

Expected invariant: 31 shared registrations across 11 shared-subject engine modules.

Resolution: R0 for tuple data; R1 for handler function symbol; R2 for loop expansion.

### EX05 — Inherited SourceGroundedSubjectEngine declarations

Supported:
- class SourceGroundedSubjectEngine(DemandDrivenSubjectEngine);
- self.declare_capability(CapabilitySpec(...)) calls in its __init__;
- capability IDs and descriptions as string Constants;
- loader lambda body exactly self._search_knowledge;
- required_fields tuple contains literal "query";
- version literal "1.0".

For each subject factory, the parser may create a subject-qualified inherited record only if:
- the subject factory resolves under EX01;
- the corresponding engine class inherits SourceGroundedSubjectEngine directly or through an explicitly supported local base-class edge;
- no override shadows the inherited capability declaration;
- the constructor does not replace/disable the inherited spec.

Expected invariant: two base declarations expanded across 25 subjects = 50 subject-scoped inherited rows. The two base templates and 50 derived rows remain distinct record kinds.

Reject unknown inheritance chains, dynamic base classes, class decorators with unknown semantics and conditional overrides.

Resolution: R0 for base declaration; R1/R2 for inheritance expansion.

### EX06 — EngineRegistry global shared tools

Supported:
- EngineCapability dataclass fields resolved from its class declaration.
- build_default_registry function contains local helper FunctionDefs arithmetic, symbolic and graph.
- definitions is a literal list of EngineCapability constructor calls.
- positional fields map to name, version, description, subjects, input_fields, output_fields and handler.
- subject/input/output fields are tuples of literal strings.
- handler is a Name resolving to one of the local helper FunctionDefs.
- one literal for-loop calls registry.register(definition).

The parser does not inspect imported helper modules or invoke any handler.

Expected invariant: three global shared callable tool records.

Reject dynamic definitions list, computed subject tuples, helper calls in field values, alternate registration flow or runtime registry mutation.

Resolution: R0/R1/R2.

### EX07 — QuestionRouter capability contracts

Supported:
- _ENGINE_CONTRACTS literal nested dict;
- subject and capability keys are string Constants;
- each value is a two-element tuple;
- first and second tuple members are sets of string Constants or exact empty set() calls;
- no set expression is evaluated.

The parser emits required_fields and optional_fields as sorted arrays but preserves original source order separately.

Reject set comprehensions, union/intersection, dynamic set constructors, dictionary unpacking and nonliteral field values.

Expected invariant: 69 raw router entries.

Resolution: R0.

### EX08 — QuestionRouter allowed subject set

Supported:
- _ALLOWED_SUBJECTS is ast.Set of string Constants.
- Duplicate literal values and case variants are reported.

Expected invariant: 28 allowed subject values.

Resolution: R0.

### EX09 — OutputValidator subject capability allowlist

Supported:
- _SUBJECT_ENGINE_CAPABILITIES is ast.Set of string Constants.
- Preserve the source set and produce sorted comparison view.

Expected invariant: 19 IDs.

Resolution: R0.

### EX10 — OutputValidator shared branches

Supported:
- top-level validate method;
- a single if/elif chain whose tests are ast.Compare with one Eq operator and left Name("capability") and right string Constant;
- record each literal capability branch in source order;
- branch body is not executed or interpreted.

Expected invariant: three shared branches (safe_arithmetic, symbolic_math, graph_engine).

Reject compound conditions, membership tests, computed right operands, nested branch identity or branch selection based on payload.

Resolution: R0 for branch identities; branch behavior remains NOT_EVALUATED.

### EX11 — API LessonRequest subject values

Supported:
- class LessonRequest(BaseModel);
- subject AnnAssign/Assign with value Field(...);
- Field keyword default is string Constant;
- pattern is a string Constant matching exact anchored grammar ^(literal|literal|...)$;
- parser accepts only ASCII subject identifiers [a-z0-9_]+ in the alternation;
- no nested groups, character classes, quantifiers, backreferences or inline flags;
- parse the literal alternation by deterministic string splitting and validate each member.

The parser does not import Pydantic or compile an arbitrary regular expression.

Expected invariant: 27 request-schema subject values.

Resolution: R0 for pattern literal; R2 for the restricted pattern grammar.

### EX12 — API persistence subject normalization

Supported:
- assignment subject_value = subject if subject in {literal string set} else "general";
- test is ast.Compare with Name("subject"), In operator and ast.Set of string Constants;
- body is the same subject Name;
- orelse is string Constant "general".

The parser emits the allow-set and default mapping. It does not infer persistence behavior from variable names alone.

Expected invariant: 25 canonical subject IDs; other accepted request values normalize to general.

Reject chained IfExp, computed set members, alternate default values or a call inside either branch.

Resolution: R2.

### EX13 — Direct test execution references

Supported:
- literal calls to GlobalCore.route(subject, capability, payload);
- literal rows in a cases list assigned inside a known test method;
- one-level test helper methods with exact forwarding:
  self.execute(subject, capability, payload) → self.core.route(subject, capability, payload);
  self.run_tool(subject, capability, payload) → self.core.route(subject, capability, payload);
  self.fail_tool(subject, capability, payload) → self.core.route(subject, capability, payload);
- a call site must supply literal subject and capability values, or refer to a literal tuple row in a recognized for-loop over cases.
- classify positive and expected-failure execution separately.

The helper method definition must be inspected and the parameter-to-route argument mapping must be exact. No general interprocedural dataflow or arbitrary alias analysis is allowed.

The 55 direct matrix cases are extracted from the literal cases list. A test name/string mentioning a capability without an execution call is only TEST_NAME_REFERENCE.

### EX14 — Generated regression templates

Supported:
- _register helper definition;
- top-level for-loop with iterator exact range(integer Constant);
- one _register call in loop body;
- subject and capability arguments are literal strings;
- test method name/payload/verification closures may be computed but are not evaluated;
- record one template and its literal expansion count, not N synthetic test records.

The eight known templates and their loop expansion counts are recorded from source. The parser does not run loops, invoke verifiers or synthesize payloads.

Dynamic setattr/hasattr in the helper is classified as a generated-test mechanism, not executed.

### EX15 — Shared handler test references

Supported:
- exact helper forwarding for run_tool/fail_tool from EX13;
- literal subject/capability arguments at call sites;
- literal expected subject/capability sets in test functions;
- count actual test methods separately from execution calls.

Expected evidence: 36 named shared handler tests. The parser does not infer independent oracle status from a test asserting that a handler returns ok.

### EX16 — Metamorphic test references

Supported:
- explicit test method names and supported literal test invocation patterns;
- record the declared property/invariant string only when literal;
- do not execute the property test or treat it as a numerical oracle.

Expected evidence: eight named metamorphic tests.

### EX17 — Optional adapter/domain test references

Supported:
- test method names;
- literal dependency availability/skip markers;
- literal capability calls;
- separate expected success, expected unavailable and skipped branches.

Do not claim an optional adapter passed merely because its test file exists or its import is guarded.

### EX18 — Import-boundary inventory

Supported:
- ast.Import and ast.ImportFrom nodes;
- literal module/name/alias values;
- record imports as syntax only;
- do not resolve/import target modules;
- flag imports of application modules inside the static parser package as forbidden;
- source files being scanned may themselves import application modules; that is not parser execution.

The import guard applies to the parser process, not to the scanned source files.

## 5. General symbol resolution rules

Only two symbol-resolution operations are allowed:
1. resolve a Name to one unique top-level FunctionDef or a literal assignment in the same source module;
2. resolve an ImportFrom alias using its literal module/name/alias fields, without importing that module.

Rules:
- no wildcard imports;
- no star import resolution;
- no dynamic __import__;
- no getattr/locals/globals/eval resolution;
- no attribute traversal beyond exact self.method in a recognized engine class;
- no module alias chain longer than one explicit import binding;
- no imported callable resolution beyond symbol identity; target source file is not imported.
- duplicate definitions or shadowed names produce ambiguity findings.
- if a local symbol is rebound after its declaration, record unresolved/ambiguous unless the extractor has an exact scope rule.

## 6. AST patterns that are always unresolved

| AST pattern | Why | Finding |
|---|---|---|
| JoinedStr/FormattedValue in an identity field | f-string requires evaluation | GRM002 |
| IfExp except exact EX12 form | computed branch selection | GRM002 |
| Call except exact approved forms | may execute arbitrary code | GRM002 |
| Lambda body call | handler target is computed at invocation | GRM002 |
| List/dict/set comprehension except EX01 | runtime expansion | GRM002 |
| Generator expression | lazy runtime iteration | GRM002 |
| NamedExpr | assignment side effect | GRM002 |
| Subscript into computed object | dynamic lookup | GRM002 |
| Attribute except self.method | runtime object lookup | GRM002 |
| Decorator other than exact dataclass recognition | class/function semantics may change | GRM002 |
| **kwargs or *args | hidden constructor values | GRM002 |
| Conditional registration inside if/try | runtime path selection | GRM002 |
| Environment/config lookup | runtime state | GRM002 |
| Dynamic import | module identity not statically fixed | GRM002 |

The parser may record these nodes and source spans but cannot guess their value.

## 7. Dataclass contract recognition

The parser needs the field order of CapabilitySpec and EngineCapability to interpret positional constructor arguments.

Supported:
- class decorator exactly @dataclass or @dataclass(frozen=True) imported from dataclasses;
- class body contains simple annotated assignments;
- field defaults are literal or absent;
- field order is source order as defined by dataclass semantics;
- no inheritance, InitVar, ClassVar, kw_only, slots, custom metaclass or custom __init__ unless separately supported.

CapabilitySpec fields in source order:
1. capability_id
2. description
3. loader
4. required_fields = ()
5. version = "1.0"

EngineCapability fields in source order:
1. name
2. version
3. description
4. subjects
5. input_fields
6. output_fields
7. handler

If dataclass decorator resolution is ambiguous or class body has unsupported semantics, positional constructor extraction is blocked; keyword-only exact fields may still be recorded if no custom initializer semantics are implied, otherwise unresolved.

## 8. Extractor output requirements

Each extractor must emit:
- extractor ID/version;
- source file SHA and exact AST span;
- matched pattern ID;
- resolution class R0–R5;
- extracted fields;
- unresolved fields and reasons;
- pattern guard checks;
- dependent invariant IDs;
- source evidence references.

A record with any required field R3/R4/R5 cannot be counted as a fully resolved declaration.

## 9. Grammar fixture acceptance matrix

Positive fixtures:
- literal dict/list/tuple/set;
- empty set() in router tuple;
- exact GlobalCore _ENGINE_MODULES + _CORE_ENGINE_FACTORIES comprehension;
- positional and keyword CapabilitySpec calls;
- zero-argument lambda to Name;
- zero-argument lambda to self.method;
- shared registration literal tuple + exact loop unpack + default-bound lambda;
- EngineCapability literal list and registration loop;
- router nested dict and two-set tuple;
- output-validator if/elif literal equality chain;
- API anchored alternation Field pattern;
- API exact subject IfExp persistence map;
- literal matrix cases and exact helper forwarding;
- regression range template without loop execution.

Negative fixtures:
- computed key/value;
- f-string identity;
- nested function call;
- lambda returning call;
- dict unpacking;
- set union;
- dynamic range bound;
- multiple loop generators;
- modified loop variable;
- conditional registration;
- alias rebinding;
- wildcard import;
- duplicate top-level function;
- unknown decorator;
- dataclass with custom __init__;
- Field pattern with nested groups/quantifiers;
- API persistence map with computed set;
- test helper forwarding with transformed arguments;
- dynamically generated test name treated as a real case.

Every negative fixture must produce a deterministic unresolved/unsupported result; it must not crash or be silently ignored.

## 10. Source-specific findings discovered in Batch 274

- GlobalCore _CORE_ENGINE_FACTORIES is a dict comprehension over literal _ENGINE_MODULES.items() calling _factory(module). The parser must resolve only the literal mapping, not invoke _factory or __import__.
- SourceGroundedSubjectEngine inherited loader lambdas point to self._search_knowledge; this is an explicit instance-method binding, not a top-level function Name.
- Direct engine declarations use both spaced and compact syntax; formatting/whitespace must not affect AST matching.
- Computer Science uses keyword loader= and required_fields= in CapabilitySpec, so positional-only extraction would be incomplete.
- Shared registrations use a default-bound lambda handler=handler and a tuple-unpacking loop; this requires the exact EX04 pattern.
- QuestionRouter uses literal sets and empty set() constructor calls inside tuples.
- OutputValidator has a literal capability set and three if/elif shared branches.
- API request subjects are encoded in a literal anchored regex pattern; API persistence uses an inline literal set in an IfExp.
- Test helpers wrap GlobalCore.route; only exact one-level forwarding is allowed.
- Regression tests dynamically generate unittest methods with setattr and range loops; parser records templates, not generated tests.

## 11. Next batch

**Batch 275 — PR0 Extractor Scope Control, Unsupported Syntax Coverage and False-Positive/Negative Evaluation Plan.**

- Define how the parser proves it scanned every required source node relevant to each extractor.
- Build an extractor-specific unsupported-syntax inventory and completeness accounting.
- Specify false-positive/false-negative evaluation against hand-reviewed source fixtures.
- Define parser coverage denominators without claiming all AST nodes are semantically understood.
- Documentation-only; no parser, tests, fixtures or CI changes.
