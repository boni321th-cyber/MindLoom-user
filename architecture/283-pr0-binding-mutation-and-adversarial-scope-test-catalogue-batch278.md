# PR0 Source-Scope Mutation and Adversarial Binding Test Catalogue — Batch 278

**Document ID:** MINDLOOM-ARCH-283  
**Research batch:** 278  
**Status:** IN_RESEARCH / DRAFT — adversarial parser test design; no fixtures or tests created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 274–282

---

## 1. Executive result

This batch defines adversarial source mutations that challenge the bounded binding resolver. The aim is not to test general Python semantics; it is to prove that the resolver refuses to infer a capability, subject, handler, router entry or test execution when shadowing, rebinding, mutation, closure capture or control-flow changes invalidate the exact source pattern.

A green parser test suite must prove both:
- valid baseline patterns resolve to the expected record and source spans;
- nearby but semantically different patterns become unresolved with a specific finding code.

The parser must never "best effort" its way through a failed binding proof.

## 2. Binding finding registry

| Code | Name | Trigger | Default report effect |
|---|---|---|---|
| BND001 | DUPLICATE_BINDING | Multiple active definitions for a tracked name | PARTIAL |
| BND002 | SHADOWED_BINDING | Local/parameter binding shadows expected module/import binding | PARTIAL |
| BND003 | REASSIGNED_BINDING | Tracked name assigned more than once | PARTIAL |
| BND004 | UNSUPPORTED_ALIAS | Tracked value assigned through unsupported alias chain | PARTIAL |
| BND005 | MUTATED_TRACKED_VALUE | update/add/pop/append/subscript mutation of tracked object | PARTIAL |
| BND006 | ESCAPED_TRACKED_VALUE | Tracked object passed to unknown function or returned dynamically | PARTIAL |
| BND007 | GLOBAL_NONLOCAL_REBIND | global/nonlocal changes tracked name resolution | PARTIAL |
| BND008 | CLOSURE_CAPTURE_UNPROVEN | Lambda/function captures mutable loop/local binding without approved default binding | PARTIAL |
| BND009 | HELPER_FORWARDING_MISMATCH | Test helper transforms/reorders/replaces route arguments | PARTIAL |
| BND010 | CONDITIONAL_REGISTRATION | Required registration is nested under unapproved control flow | PARTIAL |
| BND011 | UNKNOWN_DECORATOR | Decorator may alter class/function semantics | PARTIAL |
| BND012 | INHERITANCE_OVERRIDE | Base capability or subject identity is overridden/shadowed | PARTIAL |
| BND013 | SUBJECT_ID_PROPAGATION_MISMATCH | Subject constructor chain does not prove normalized literal identity | PARTIAL |
| BND014 | RECEIVER_BINDING_AMBIGUOUS | Instance receiver cannot be proven from class method scope | PARTIAL |
| BND015 | UNKNOWN_SCOPE_BINDING | Relevant scope contains unsupported binding construct | PARTIAL |
| BND016 | INTERPROCEDURAL_DEPTH_EXCEEDED | Resolution requires more than approved call/constructor depth | PARTIAL |
| BND017 | DATACLASS_SEMANTICS_UNPROVEN | Constructor field order cannot be proven from approved dataclass syntax | PARTIAL |
| BND018 | TRACKED_NAME_DELETED | del statement removes a tracked binding | PARTIAL |
| BND019 | LOOP_CARRIED_REBIND | Loop changes a tracked binding outside approved exact pattern | PARTIAL |
| BND020 | PATTERN_CAPTURE_BINDING | Match/case capture affects a tracked name | PARTIAL |

If an import or execution occurs in the static parser process, the relevant ENV001 safety finding is fatal. Binding findings do not downgrade a fatal source/parser failure.

## 3. Adversarial test catalogue

### 3.1 Module-level shadowing and duplicate definitions

| ID | Mutation | Expected outcome |
|---|---|---|
| A01 | Import CapabilitySpec, then assign CapabilitySpec = other | BND003; EX03/EX04 unresolved |
| A02 | Two top-level definitions named _ENGINE_MODULES | BND001; EX01 unresolved |
| A03 | Assign _ALIASES twice with different literal maps | BND003; alias map not COMPLETE |
| A04 | Define two handler functions with same name | BND001; handler binding ambiguous |
| A05 | Import CapabilitySpec under alias Spec and call Spec without alias grammar | BND004; unsupported constructor alias |
| A06 | Wildcard import provides CapabilitySpec | BND004; import unresolved |
| A07 | Assign alias = CapabilitySpec then call alias | BND004; no generic alias resolution |
| A08 | Use module attribute registry.CapabilitySpec | unsupported unless exact import-alias rule explicitly allows it |

### 3.2 Function-local shadowing and lexical binding

| ID | Mutation | Expected outcome |
|---|---|---|
| A09 | Method parameter named CapabilitySpec shadows imported constructor | BND002 |
| A10 | Local assignment CapabilitySpec = None appears after call in function | BND002 under Python local-binding rule |
| A11 | Function declares global _ALIASES and reassigns it | BND007 |
| A12 | Function declares nonlocal handler and reassigns it | BND007 |
| A13 | Function parameter named engine shadows expected instance receiver | BND002/BND014 |
| A14 | A nested function shadows subject variable | BND002; no outer binding leak |
| A15 | Class attribute named CapabilitySpec used instead of imported constructor | BND002 or BND004 |
| A16 | Name is bound only in exception handler then used outside | BND015; exception target lifetime unsupported |

The parser must respect Python's lexical local-variable classification. A name assigned anywhere in a function is local throughout that function, even if the assignment appears after a textual read.

### 3.3 Lambda and closure capture

| ID | Mutation | Expected outcome |
|---|---|---|
| A17 | lambda handler=handler: handler exact EX04 pattern | resolve R2 |
| A18 | lambda: handler closes over loop variable | BND008 |
| A19 | lambda handler=other: handler where other differs from tuple variable | BND008 |
| A20 | lambda handler=handler, x=dynamic: handler | unsupported extra default |
| A21 | lambda: handler() | dynamic call unresolved |
| A22 | lambda: self._search_knowledge exact base pattern | resolve R1 |
| A23 | lambda: self.method where self was rebound | BND014 |
| A24 | handler variable reassigned after tuple unpack and before lambda creation | BND003/BND008 |

A17 and A18 are deliberately paired: the default-bound form is supported; ordinary loop closure capture is not.

### 3.4 Shared registration loop mutations

| ID | Mutation | Expected outcome |
|---|---|---|
| A25 | Tuple order changes from (id, description, handler, fields) | EX04 mismatch; BND015 |
| A26 | Loop target names reorder but constructor args do not | BND009 or EX04 mismatch |
| A27 | Loop target has five names | EX04 mismatch |
| A28 | Registration dictionary uses dict comprehension | unsupported dynamic registration |
| A29 | capabilities dictionary is reassigned after literal declaration | BND003 |
| A30 | capabilities.update(extra) before loop | BND005 |
| A31 | capabilities passed to unknown helper before registration | BND006 |
| A32 | Registration loop has if-filter | EX04 mismatch; BND010 |
| A33 | Registration call occurs inside try/except | BND010 |
| A34 | Two registration loops consume same map | BND001/EX04 ambiguity |
| A35 | Handler field becomes getattr(module, name) | BND004; dynamic handler |
| A36 | Engine subject_id changes before registration call | BND013/BND003 |

### 3.5 Subject ID propagation mutations

| ID | Mutation | Expected outcome |
|---|---|---|
| A37 | Literal "history" passed to super and helper called after | resolve R2 |
| A38 | Subject literal "History" mixed case | BND013; not normalized fixed point |
| A39 | Subject literal contains spaces | BND013 |
| A40 | Subject ID computed by variable or function call | BND013 |
| A41 | register_discipline_capabilities(self) occurs before super().__init__ | BND013 |
| A42 | self.subject_id reassigned between super and registration | BND013 |
| A43 | Registration helper called with a different object | BND014 |
| A44 | Engine inherits unknown intermediate base | BND016 |
| A45 | Base class changes from SourceGroundedSubjectEngine | BND012 |
| A46 | Subclass overrides capability_manifest or declare_capability in a way that shadows inherited behavior | BND012 |

### 3.6 EngineRegistry binding mutations

| ID | Mutation | Expected outcome |
|---|---|---|
| A47 | definitions list uses helper call result | EX06 unresolved |
| A48 | EngineCapability handler points to ambiguous local function | BND001 |
| A49 | registry.register receives another variable | EX06 pattern mismatch |
| A50 | definitions list mutated before register loop | BND005 |
| A51 | helper name rebound after definition | BND003 |
| A52 | EngineCapability constructor adds unknown keyword | BND017/EX06 unresolved |

### 3.7 Test helper forwarding mutations

| ID | Mutation | Expected outcome |
|---|---|---|
| A53 | execute(subject, capability, payload) forwards same args in same order | resolve R2 |
| A54 | helper swaps subject and capability | BND009 |
| A55 | helper rewrites capability.lower() | BND009 |
| A56 | helper substitutes a default payload | BND009 |
| A57 | helper calls self.core.route twice | BND009 |
| A58 | helper calls another helper before route | BND016 |
| A59 | route receiver is self.other_core | BND009 |
| A60 | route arguments come from environment/fixture lookup | BND009 |
| A61 | test method calls helper with literal subject/capability | resolve R2 |
| A62 | test name mentions capability but contains no helper/route call | NOT_A_CANDIDATE for execution |
| A63 | test helper call is nested in unsupported conditional | BND010 |
| A64 | test helper method is overridden in subclass | BND012 |

### 3.8 Regression template mutations

| ID | Mutation | Expected outcome |
|---|---|---|
| A65 | _register called once inside for i in range(25) | one template, expansion 25 |
| A66 | range bound computed by variable | unresolved expansion count |
| A67 | _register called twice in loop body | template count mismatch |
| A68 | subject or capability argument computed | unresolved template |
| A69 | method name f-string evaluated by parser | parser safety violation |
| A70 | parser materializes 200 fake case records | acceptance failure; only templates allowed |
| A71 | generated test method name collides via dynamic setattr | unresolved duplicate generated method risk |

### 3.9 Decorators, match/case and other scope bindings

| ID | Mutation | Expected outcome |
|---|---|---|
| A72 | Unknown decorator added to engine class | BND011 |
| A73 | @dataclass imported under alias and used | BND017 unless alias explicitly supported |
| A74 | Match/case captures tracked subject name | BND020 |
| A75 | Walrus assignment changes tracked variable in comprehension | BND015 |
| A76 | with/as binds tracked handler name | BND015 |
| A77 | except handler binds tracked capability name | BND015 |
| A78 | async loop rebinds tracked name | BND019 |
| A79 | nested comprehension shadows subject variable | BND002 |
| A80 | class body assignment shadows imported capability constructor | BND002 |

## 4. Deterministic mutation fixture protocol

Each mutation fixture must contain:
- fixture ID;
- extractor ID;
- base source pattern;
- single controlled mutation;
- expected candidate detector IDs;
- expected terminal classification;
- expected finding code;
- expected report status;
- expected source span;
- expected record count delta;
- reason why the mutation invalidates the original proof.

One fixture should change one semantic condition at a time. Avoid combining multiple defects into a fixture because the parser's primary finding precedence would obscure the targeted behavior.

Fixtures must be source snippets only; they are not fake engine implementations or learner data.

## 5. Mutation invalidation order

When several defects affect one binding, report the earliest causal defect and retain downstream checks as NOT_EVALUATED:
1. source/hash integrity;
2. lexical binding ambiguity;
3. mutation/alias invalidation;
4. unsupported control-flow;
5. pattern mismatch;
6. relationship/parity mismatch.

Do not emit dozens of secondary "missing capability" errors from one shadowed CapabilitySpec import.

## 6. Reformatting and line movement

Three identities must be distinguished:

### Source locator identity
Includes source blob hash and byte offsets. Whitespace/line-ending changes alter it.

### Semantic record identity
Derived from record kind and qualified subject/capability identity. It can remain the same across formatting-only edits.

### Proof receipt identity
Includes source locator IDs and proof path. It changes when source locations or bytes change.

Acceptance:
- formatting-only mutation preserves the semantic record set;
- source locator and report digest change because the source snapshot changed;
- binding proof outcome remains semantically equivalent;
- moving a declaration changes source span and locator, not capability identity;
- a change that reorders constructor arguments or alters loop semantics changes the proof outcome.

## 7. Parser safety and isolation tests

The adversarial suite also proves:
- no application module import;
- no handler call;
- no class instantiation;
- no lambda invocation;
- no ast.literal_eval;
- no ast.unparse;
- no compile/exec/eval;
- no subprocess other than the approved parser boundary;
- no network, database, provider or secret access;
- bounded output and deterministic failure.

A parser that passes extraction tests but violates any isolation rule is not releasable.

## 8. Acceptance criteria

- [ ] All A01–A80 adversarial cases have expected outcomes documented.
- [ ] Every finding code is stable and source-span-bound.
- [ ] Exact EX01–EX18 positive patterns remain resolved.
- [ ] Shadowed/rebound names never resolve as the original import/literal.
- [ ] Closure capture is distinguished from default-bound lambda capture.
- [ ] Mutated maps and passed mutable values are invalidated.
- [ ] Subject ID propagation requires exact constructor order and normalized literal.
- [ ] Test helper forwarding is exactly one level and argument-preserving.
- [ ] Regression templates are counted but never executed or expanded into fake records.
- [ ] Formatting-only changes preserve semantic record set but alter source locators.
- [ ] No application code is imported or executed.

## 9. Next batch

**Batch 279 — PR0 Source-to-Report Proof Graph, Dependency Ordering and Incremental Revalidation.**

- Define the directed proof graph connecting files, bindings, candidates, records, relationships, invariants and digests.
- Specify topological resolution order and cycle handling.
- Define incremental revalidation rules when one source blob changes.
- Prevent stale downstream records from surviving a changed source dependency.
- Documentation-only; no parser, tests, fixtures or CI changes.
