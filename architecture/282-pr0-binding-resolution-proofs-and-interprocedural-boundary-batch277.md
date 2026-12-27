# PR0 Scope/Binding Resolution Proofs and Interprocedural Boundary for Shared Registrations and Tests — Batch 277

**Document ID:** MINDLOOM-ARCH-282  
**Research batch:** 277  
**Status:** IN_RESEARCH / DRAFT — bounded static binding proof specification; no parser created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 274–281

---

## 1. Executive result

PR0 needs a small, explicit binding resolver to connect literal values to the declaration/route/test node that consumes them. It does not need, and must not claim, general Python data-flow analysis.

Only six bounded interprocedural patterns are proposed:
1. GlobalCore literal module map → exact factory dictionary comprehension.
2. Subject engine constructor → SourceGroundedSubjectEngine → DemandDrivenSubjectEngine subject ID → shared registration call.
3. Shared registration tuple → loop-unpacked fields → default-bound lambda → handler function symbol.
4. Direct CapabilitySpec constructor → literal fields and local handler symbol.
5. EngineRegistry local handler definitions → EngineCapability literal list → register loop.
6. Test literal case/helper call → exact one-level wrapper → GlobalCore.route call; plus regression template call → template metadata only.

All other aliasing, data flow, function calls, branch-dependent values and runtime object behavior remain unresolved. The parser never invokes the functions it analyzes.

## 2. Binding resolver data model

Every binding is represented as:

| Field | Meaning |
|---|---|
| binding_id | Stable ID from source locator + scope + identifier |
| name | Identifier spelling |
| scope_id | Exact lexical scope |
| binding_kind | ASSIGNMENT, ANNOTATION, PARAMETER, FUNCTION, CLASS, IMPORT, LOOP_TARGET, COMPREHENSION_TARGET, EXCEPTION_TARGET, WITH_TARGET |
| value_node_locator | Source locator for the defining AST node |
| definition_order | Source-order position within scope |
| resolution_state | UNIQUE, SHADOWED, REASSIGNED, AMBIGUOUS, DYNAMIC |
| origin_binding_id | Binding from which this value is derived, if supported |
| consumed_by | Candidate IDs that read this binding |

A binding may be used to resolve a value only if its state is UNIQUE and the extractor rule explicitly permits that binding kind.

## 3. Scope resolution rules

### 3.1 Module scope
- Collect top-level imports, assignments, functions and classes.
- Only literal assignment values and unique local definitions are eligible.
- Repeated assignment to a tracked name marks it REASSIGNED.
- A module-level name cannot be resolved from a later runtime mutation or unknown call.
- Module-level order is preserved for mutation-before/after-use analysis.

### 3.2 Class scope
- Class body is a distinct namespace.
- Method definitions are recorded as class members, not module functions.
- A method's first positional parameter is treated as receiver only for the exact supported class method grammar.
- Class decorators other than recognized dataclass syntax make class semantics unresolved for constructor interpretation.
- Base classes must be literal Name/Attribute references with a supported import binding.

### 3.3 Function scope
- Parameters shadow outer bindings.
- Local assignment anywhere in a function makes that name local under Python's lexical rules; a read-before-assignment is not resolved as an outer module constant.
- global/nonlocal declarations for tracked names block ordinary local resolution.
- nested functions form their own scopes.
- closure variables are unresolved unless one of the exact lambda default-binding patterns applies.
- arbitrary closure capture is not evaluated.

### 3.4 Comprehension scope
- Comprehension targets are local to the comprehension.
- EX01 supports one exact dict comprehension with one generator and no filters.
- All other comprehensions remain unresolved when used to derive required records.
- A comprehension target must not be mistaken for a module or function binding.

### 3.5 Binding invalidation
Any of the following invalidates a tracked binding unless an extractor has an explicit rule:
- reassignment;
- augmented assignment;
- delete;
- mutating method call;
- subscript/attribute assignment;
- passing the object to an unknown function;
- aliasing to another mutable name;
- global/nonlocal rebinding;
- conditional write;
- loop-carried write outside an exact approved pattern.

No whole-program alias analysis is attempted.

## 4. Proof P1 — GlobalCore factory comprehension

Source facts:
- _ENGINE_MODULES is a literal dict of subject ID → module stem.
- _CORE_ENGINE_FACTORIES is a dict comprehension over _ENGINE_MODULES.items().
- The comprehension target is (subject, module).
- The value is _factory(module).

Static proof obligations:
1. Exactly one module-scope literal assignment to _ENGINE_MODULES.
2. No later mutation/reassignment of _ENGINE_MODULES.
3. Exactly one _CORE_ENGINE_FACTORIES assignment.
4. One generator only.
5. Target tuple contains exactly two simple Names.
6. Iterator is exact _ENGINE_MODULES.items() call.
7. Key expression is the subject target Name.
8. Value expression is exact _factory(module_target).
9. No if filters or extra generators.
10. _factory itself is recorded as dynamic import factory; it is never called or evaluated.

Output:
- subject ID;
- module stem;
- factory expression source span;
- pattern ID EX01_FACTORY_COMPREHENSION_V1;
- resolution R2.

This proves the declared mapping, not that a module imports or engine factory executes successfully.

## 5. Proof P2 — Subject ID propagation to shared registration

The 11 shared-subject engine constructors call register_discipline_capabilities(self). The shared helper selects a list using engine.subject_id. A static parser must prove which subject key is used without constructing an engine.

### 5.1 Required chain

1. GlobalCore factory map resolves subject ID → module.
2. Module contains a unique engine class.
3. Engine class directly inherits SourceGroundedSubjectEngine.
4. Engine __init__ calls super().__init__ with a literal subject ID as the first positional argument.
5. The literal is already normalized: non-empty, lower-case, no surrounding whitespace and no spaces requiring replacement.
6. SourceGroundedSubjectEngine.__init__ forwards its subject_id parameter as the first positional argument to super().__init__.
7. DemandDrivenSubjectEngine.__init__ assigns normalized subject ID to self.subject_id.
8. The normalization expression is exactly subject_id.strip().lower().replace(" ", "_").
9. The engine constructor calls register_discipline_capabilities(self) after the super call.
10. No write to self.subject_id occurs between super and registration.
11. No conditional branch or try/except controls whether registration occurs.

The parser uses literal argument propagation through the exact constructor chain. It does not call super(), instantiate the class or evaluate the normalization expression. It verifies that the supplied literal already satisfies the normalization fixed point.

### 5.2 Failure cases
- class inherits an unknown base;
- super call subject ID is computed;
- subject ID contains spaces or mixed case;
- registration occurs before super initialization;
- registration is conditional;
- self.subject_id is reassigned;
- multiple super calls make order ambiguous;
- helper called with another object rather than self.

Any failure marks subject ownership unresolved for that shared registration.

## 6. Proof P3 — Shared tuple to CapabilitySpec handler

The shared helper's literal capabilities dictionary contains tuples:

(capability_id, description, handler_name, required_fields)

The function then unpacks each tuple in one for-loop and creates CapabilitySpec with a default-bound lambda.

Static proof obligations:
1. capabilities dictionary is literal and unique.
2. Each value is a list of 4-element tuples.
3. Tuple field 2 is a simple Name with one unique top-level FunctionDef.
4. Loop target is exactly four Names in tuple order.
5. Loop iterable is capabilities.get(engine.subject_id, []) with exact receiver/arguments.
6. CapabilitySpec call is inside that loop.
7. Positional arguments map to the four loop target Names in the correct order.
8. Loader is lambda handler=handler: handler, with exactly one positional default and body Name(handler).
9. No other default, closure or assignment changes handler.
10. Version is the literal approved version.
11. No second registration call exists in the loop body.

Why the default-bound lambda is supported:
- the lambda's parameter default is the loop's handler Name;
- the lambda body returns that parameter;
- Python evaluates the default when the lambda object is created, so each registration captures that tuple's handler binding;
- this is a syntactic proof only; the parser does not create or call the lambda.

If the lambda becomes lambda: handler, it captures a loop variable by closure and is not equivalent under the supported proof. It becomes unresolved.

## 7. Proof P4 — Direct CapabilitySpec constructor and handler binding

Constructor field schema comes from the exact CapabilitySpec dataclass declaration.

Supported:
- positional/keyword field binding with no duplicates;
- literal ID, description, required_fields and version;
- loader lambda with no parameters and body Name resolving to a unique function in the same module;
- loader lambda with no parameters and body self.method inside a recognized engine class;
- omitted version only where the dataclass default is explicit and unchanged.

Handler binding proof:
- Name resolves to one unique FunctionDef in the same module scope;
- no later rebinding of the handler name;
- no decorator except explicitly reviewed decorators;
- no import alias chain beyond one exact ImportFrom alias;
- no runtime callable check is attempted.

If the function is imported from another module, the parser records the import reference but does not follow/import it unless the manifest includes that module and an explicit extractor rule supports it.

## 8. Proof P5 — EngineRegistry local handlers and definitions

Source pattern:
- build_default_registry defines local helper functions arithmetic, symbolic and graph;
- definitions is a literal list of EngineCapability calls;
- each handler field is a local Name resolving to one helper;
- a single for-loop calls registry.register(definition).

Static proof obligations:
1. The build_default_registry function is unique.
2. The helper function definitions are in its lexical scope.
3. The definitions list is literal.
4. Each EngineCapability constructor field maps to the dataclass field schema.
5. handler Name resolves to the unique local helper definition.
6. registry.register receives the loop variable from the exact definitions list.
7. No list mutation/reassignment occurs before the loop.
8. No other register calls in the function are omitted.

The helper bodies are not analyzed as executable global shared tools; their source spans and symbol names are recorded only.

## 9. Proof P6 — Test helper forwarding

Known helpers:
- SubjectEngineCapabilityMatrixTests.execute(subject, capability, payload) calls self.core.route(subject, capability, payload).
- CrossDisciplineCapabilityTests.run_tool(subject, capability, payload) calls self.core.route(subject, capability, payload).
- CrossDisciplineCapabilityTests.fail_tool(subject, capability, payload) calls self.core.route(subject, capability, payload).

Supported proof:
1. The helper is defined in a recognized test class.
2. Its parameter names are unique and stable.
3. Its body contains exactly one relevant route call.
4. The receiver is self.core.
5. The route call arguments are exactly the helper parameters in the same order.
6. No argument transformation, default substitution, reassignment or branch exists.
7. The test call site supplies literal subject and capability strings, plus a payload literal or a recognized literal case tuple.
8. The test call is inside a test method.

Reject helper forwarding if:
- the helper calls another helper;
- parameters are transformed or normalized;
- route receiver is not self.core;
- call is inside a conditional or loop not explicitly supported;
- capability/subject values come from fixtures, environment or runtime data;
- multiple route calls occur in one helper;
- helper method name is reused for another behavior.

The supported interprocedural depth is exactly one helper edge. No generic call graph or arbitrary dataflow is built.

## 10. Proof P7 — Regression template metadata

The regression file dynamically creates unittest methods.

Static proof:
1. _register helper definition is unique.
2. Recognized top-level for-loop iterator is exact range(literal integer).
3. Loop body has exactly one _register call.
4. Subject and capability args are literal strings.
5. Method-name f-string and payload/verification closure remain unexecuted.
6. Record one template with the literal expansion count.
7. Do not synthesize the individual tests or payloads.

If the loop count, call count or argument source changes, the template becomes unresolved. The parser must not evaluate range, f-strings, closures, setattr or verify callbacks.

## 11. Alias and mutation invalidation

### 11.1 Aliases
Examples:
- alias = _ENGINE_MODULES;
- factory_map = _CORE_ENGINE_FACTORIES;
- spec = CapabilitySpec;
- route = self.core.route.

All aliases are detected. Only aliases explicitly defined by an extractor grammar are resolved. Others are recorded as dynamic alias candidates and invalidate the affected value if the alias is used to mutate or register.

### 11.2 Mutation
- _ENGINE_MODULES.update(...), _ALIASES.update(...), set.add/discard, list.append/extend, dict.setdefault/pop, subscript assignment and augmented assignment all invalidate the static map.
- Passing a tracked map to an unknown function is treated as potential mutation.
- Mutation after extraction does not erase the literal source record; it changes the claim from complete declaration map to unresolved runtime-effective map.
- The parser must not infer no mutation merely because no known method name was found; unknown calls receiving the object are also blockers.

## 12. Interprocedural depth boundary

| Pattern | Maximum depth | Allowed |
|---|---:|---|
| GlobalCore map comprehension | one comprehension | yes |
| Subject constructor → SourceGrounded → DemandDriven | two explicit base-constructor forwarding edges | yes |
| Shared registration tuple → loop → lambda default | one loop + one lambda | yes |
| Direct handler Name → local FunctionDef | one symbol binding | yes |
| EngineRegistry list → loop register | one loop | yes |
| Test call → one helper → route | one helper edge | yes |
| Test call → helper → helper → route | two helper edges | no |
| Dynamic import → module → handler | any | no |
| Arbitrary alias chain | any | no |
| General call graph/data-flow | any | no |

A deeper source pattern must be added as a new explicit extractor grammar version and separately reviewed. No recursive "best effort" resolution.

## 13. Binding proof receipt

Each resolved record should include:
- proof_id;
- extractor_id and pattern version;
- ordered binding edges;
- source locator IDs for each definition/use;
- scope IDs;
- mutation scan result;
- shadowing scan result;
- control-flow ancestry;
- interprocedural depth used;
- proof outcome and failure reason.

The proof receipt is part of the canonical report payload. It allows a reviewer to see why a literal value was associated with a handler/subject/test without relying on runtime introspection.

## 14. Acceptance tests

- [ ] Every proof pattern has one positive and multiple negative fixtures.
- [ ] Shared subject ID propagation checks constructor order and normalized literal.
- [ ] Default-bound lambda capture is distinguished from closure capture.
- [ ] Direct lambda-to-Name and lambda-to-self.method are distinct cases.
- [ ] EngineRegistry local function resolution is scope-correct.
- [ ] Test helper forwarding rejects any argument transformation.
- [ ] Two-level helper chain is unresolved.
- [ ] Aliases and mutations invalidate tracked bindings.
- [ ] Branch/loop/try wrapping is rejected unless exact grammar permits it.
- [ ] All binding edges have source spans.
- [ ] No helper, constructor, lambda or engine is executed.
- [ ] No application module is imported.

## 15. Next batch

**Batch 278 — PR0 Source-Scope Mutation and Adversarial Binding Test Catalogue.**

- Define mutation fixtures for rebinding, shadowing, aliasing, global/nonlocal, mutation calls and control-flow.
- Cover false resolution from lexical shadowing and loop-variable capture.
- Define exact expected finding codes and status for each adversarial case.
- Validate proof receipts remain deterministic under source reformatting and line movement.
- Documentation-only; no parser, tests, fixtures or CI changes.
