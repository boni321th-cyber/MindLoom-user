# PR0 Parser Test Fixture Catalogue and Static Grammar Coverage Matrix — Batch 265

**Document ID:** MINDLOOM-ARCH-270  
**Research batch:** 265  
**Status:** IN_RESEARCH / DRAFT — parser test specification only; no tests or fixtures created  
**Parent:** Documents 253, 254, 268 and 269  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

---

## 1. Purpose

This batch defines how the future PR0 parser is tested without importing or executing MindLoom application code.

The parser tests must prove:
- each supported AST grammar is recognized;
- every unsupported/dynamic construct is reported as unresolved;
- duplicate and collision cases are not silently overwritten by Python semantics;
- source line/column provenance is correct;
- cross-file subject/capability ownership is consistent;
- the inventory count assertions are reproducible;
- generated test references are recorded without executing the test module;
- parsing is deterministic across processes.

The synthetic snippets below are parser-language fixtures, not fake application data or dummy engine tests. They validate the parser itself. Domain correctness remains covered by the real 58-capability tests and independent oracle work.

## 2. Parser test harness contract

### 2.1 Allowed harness behavior

- Import only the new static parser module and Python standard library.
- Pass in-memory Python source strings to ast.parse.
- Assert extracted record objects, source spans and finding codes.
- Build a synthetic multi-file source map from strings in memory.
- Compare deterministic JSON outputs.
- Run the parser in subprocesses with fixed input and hash seeds.

### 2.2 Forbidden harness behavior

- Do not import src.engines or api.index.
- Do not import scripts.audit_engine_dependencies.
- Do not instantiate GlobalCore or any subject engine.
- Do not call CapabilitySpec loaders, execute, route, build_inventory or capability_catalog.
- Do not install/load RDKit, Cantera, ChemPy, SciPy, SymPy, Pint or other domain packages.
- Do not connect to Supabase, SQLite/RAG, providers, public APIs or the network.
- Do not execute source text with eval, exec, compile or importlib.
- Do not write to project source during parser tests.

### 2.3 Test runner

The initial parser test module should use the repository's existing unittest style. The parser test job should run in a clean Python 3.12 environment and not install science-core extras.

The current production requirements.txt and requirements-optional/science-core.txt remain unchanged. JSON Schema validator and JCS library choices remain separate dependency decisions; no new package is implied by this test catalogue.

## 3. Positive grammar fixtures

Each fixture is a small in-memory source string with an explicit expected record/finding set.

| Fixture ID | Grammar | Positive case | Required assertion |
|---|---|---|---|
| P01 | subject factory map | 25 literal string keys and module names | exact key set/count |
| P02 | global AI subject tuple | literal general/science tuple | exact values and order policy |
| P03 | alias map | 19 literal aliases to canonical IDs | exact mapping, no chains |
| P04 | reordered literal map | same mapping with reordered keys | same canonical inventory digest |
| P05 | multiline literal map | whitespace/comments/trailing commas | same records and correct spans |
| P06 | shared engine constructor | literal subject ID/display/version | subject binding |
| P07 | shared registration call | register_discipline_capabilities(self) | exact call recognized |
| P08 | shared capability dictionary | literal 11 subject keys | exact subject map |
| P09 | shared four-tuple | ID, description, handler Name, required tuple | exact record and handler reference |
| P10 | lambda handler default | lambda handler=handler: handler | expression preserved; not invoked |
| P11 | direct CapabilitySpec | literal ID/version/required_fields | exact declaration record |
| P12 | dynamic description f-string | JoinedStr with constructor display variable | raw expression retained; rendered status dynamic |
| P13 | inherited base declaration | two literal retrieval IDs | two base templates |
| P14 | inherited subject expansion | 25 literal factory IDs | 50 qualified inherited rows |
| P15 | EngineRegistry shared tool | three literal EngineCapability calls | three global shared records |
| P16 | router nested map | 25 subject blocks and literal pair values | 69 router entries |
| P17 | router allowed set | 28 literal strings | exact set and count |
| P18 | validator allowlist | 19 literal IDs | exact set and count |
| P19 | validator explicit branches | literal if/elif capability strings | three shared branches and spans |
| P20 | direct test matrix | 55 literal subject/capability/payload tuples | 55 unique pairs |
| P21 | direct test metadata | tuple with extra trailing fields | first two identity literals extracted; metadata span retained |
| P22 | regression generator loop | for i in range(25), exact _register call | template count=25 without executing loop |
| P23 | eight regression templates | eight literal subject/capability pairs | eight templates; aggregate expected case count 200 |
| P24 | f-string test method name | exact bounded i+1 formatting expression | preserve name template; do not execute f-string |
| P25 | source line spans | one-line and multiline constructs | start/end line and column correctness |
| P26 | comments and blank lines | comments inserted around declarations | record identity unchanged; spans updated |
| P27 | Unicode source | Bangla string literal in description | exact Unicode code points preserved |
| P28 | multiple assignments | independent literal assignments in one module | no accidental cross-scope capture |
| P29 | class/function scope | same identifier in different scopes | correct lexical ownership |
| P30 | source map links | parent constructor + child registration | exact source-ref relationship |

## 4. Negative and unresolved grammar fixtures

| Fixture ID | Invalid/dynamic case | Required finding |
|---|---|---|
| N01 | duplicate subject factory key | duplicate_subject_factory |
| N02 | duplicate normalized alias key | duplicate_alias |
| N03 | alias target is another alias | alias_chain_not_allowed |
| N04 | alias target unknown | alias_target_unknown |
| N05 | dynamic subject ID | dynamic_subject_id |
| N06 | dynamic capability ID | dynamic_capability_id |
| N07 | required_fields built from a function call | dynamic_required_fields |
| N08 | shared registration tuple has three/five elements | shared_tuple_arity_invalid |
| N09 | shared handler is imported alias with unresolved origin | unresolved_handler_binding |
| N10 | handler Name has no function definition | handler_definition_missing |
| N11 | shared dictionary subject has no engine module | shared_subject_without_engine |
| N12 | engine constructor ID differs from helper key | shared_registration_subject_mismatch |
| N13 | register_discipline_capabilities call absent | shared_registration_call_missing |
| N14 | CapabilitySpec is wrapped in unsupported helper call | unsupported_dynamic_registration |
| N15 | registration guarded by dynamic condition | dynamic_registration_condition |
| N16 | router contract uses dynamic set/dict value | router_contract_unresolved |
| N17 | required/optional overlap | required_optional_overlap |
| N18 | router subject unknown | router_unknown_subject |
| N19 | validator allowlist contains non-string expression | validator_allowlist_unresolved |
| N20 | validator branch uses dynamic capability comparison | validator_branch_unresolved |
| N21 | test case capability is variable | test_case_unresolved |
| N22 | test matrix pair duplicated | duplicate_test_pair |
| N23 | generated regression loop uses range variable bound dynamically | generated_test_count_unknown |
| N24 | generated _register subject/capability arguments dynamic | generated_test_identity_unresolved |
| N25 | range bound is function call or variable | unsupported_generated_test_loop |
| N26 | comprehension used to construct capability map | unsupported_dynamic_container |
| N27 | decorator/metaclass can execute code at import | forbidden_runtime_construct |
| N28 | syntax error | python_syntax_error |
| N29 | invalid UTF-8 bytes | utf8_decode_error |
| N30 | source file SHA does not match pinned manifest | source_sha_mismatch |
| N31 | missing required source file | source_not_found |
| N32 | duplicate object keys in report JSON | duplicate_json_key |
| N33 | NaN/Infinity in report | non_finite_number |
| N34 | unsupported AST node appears in identity expression | unexpected_ast_node |
| N35 | lambda calls handler instead of returning reference | loader_expression_unresolved |
| N36 | alias normalization collides with canonical ID | alias_canonical_collision |
| N37 | subject ID case/whitespace collision | normalized_subject_collision |
| N38 | report omits unresolved source declaration | inventory_completeness_failure |

A negative fixture passes only if the parser emits the expected finding and does not silently produce a complete record.

## 5. Restricted generated-test grammar

The 200 regression tests are dynamically registered by tests/test_engine_regression_200.py. The parser must not import that module.

Recognize only a narrow template:
- for-loop target is one Name;
- iterator is a call to Name("range") with one literal integer argument;
- bound is exactly 25 for the observed source;
- loop body contains a direct call to Name("_register");
- subject and capability arguments are string literals;
- generated test name is a JoinedStr with one bounded integer-format expression derived from the loop target;
- no nested call is executed or evaluated.

The parser may emit:
- eight generated regression template records;
- literal subject/capability identity per template;
- literal loop count 25;
- aggregate generated_case_count=200;
- raw f-string name template;
- source span.

It must not evaluate the expected formula, payload expression, helper body or generated test function. If the template changes beyond this restricted grammar, generated_test_count becomes unknown and the report fails completeness for that test inventory category.

## 6. Cross-file integration fixtures

| Integration ID | Source records combined | Expected result |
|---|---|---|
| I01 | GlobalCore factories + all 25 engine constructors | exact subject set equality |
| I02 | 11 shared engine constructors + shared helper dictionary | exact 11-key mapping |
| I03 | 14 direct modules + CapabilitySpec declarations | 27 direct declarations |
| I04 | shared helper tuples | 31 shared declarations |
| I05 | inherited base + 25 factory subjects | 50 inherited rows |
| I06 | direct + shared + inherited | 108 subject-scoped rows |
| I07 | EngineRegistry literal tools | 3 global shared rows |
| I08 | I06 + I07 | 111 raw registration rows |
| I09 | router map + subject registry | 69 router entries, all subject keys known |
| I10 | router allowed set + alias map | 28 accepted values and geo dead-branch finding |
| I11 | validator allowlist + router dispositions | parity findings, not guessed semantics |
| I12 | direct matrix + declarations | 55 unique direct test pairs; 3 matrix omissions |
| I13 | optional Chemistry tests + dependency audit | dependency-aware test status, not success-path assumption |
| I14 | generated regression templates | 8 templates × 25 = 200 generated test cases |
| I15 | all sources + SHA manifest | every source path and hash verified |

## 7. Determinism and parser quality metrics

The parser test report should include:
- grammar_production_count;
- positive_fixture_count;
- negative_fixture_count;
- cross_file_integration_fixture_count;
- unresolved_finding_count;
- source_span_assertion_count;
- duplicate/collision assertion count;
- generated_template_count;
- generated_case_count;
- parser_branch_coverage (if measured);
- source files parsed;
- AST node kinds encountered;
- unsupported node count;
- canonical output digest.

Do not use line coverage as the only parser quality metric. A parser can execute every line while silently omitting a source grammar form.

## 8. Mutation tests

The parser must be challenged with deliberate source mutations:
- remove one engine factory entry;
- add a duplicate alias;
- change a canonical subject key;
- remove one shared helper tuple;
- duplicate one subject/capability pair;
- change required_fields from tuple to dynamic expression;
- change router optional fields;
- remove one validator allowlist ID;
- change one validator branch condition;
- change one direct test pair;
- change generated range(25) to range(variable);
- add a dynamic helper wrapper around CapabilitySpec.

Every mutation must produce the expected count/parity/finding change. Mutation tests must operate on in-memory source strings, not the actual repository working tree.

## 9. Source integration tests vs synthetic parser tests

Two separate classes of tests are required:

### Synthetic parser tests
- use in-memory Python snippets;
- verify parser grammar and failure handling;
- do not depend on current repository file content;
- do not import application code.

### Pinned source integration tests
- read source files from the exact commit checkout;
- verify expected counts, IDs, ownership and SHA;
- parse text only;
- no engine imports or handler calls.

A passing synthetic parser test does not prove the current repository source inventory is complete. A passing source integration test does not prove runtime manifest parity. Keep these statuses separate.

## 10. Dependency and tool choices remain open

- AST parsing uses the Python standard library.
- JSON Schema Draft 2020-12 validation requires a compatible validator; the exact test-only validator is not selected.
- RFC 8785 JCS requires a conforming implementation; do not write a partial custom canonicalizer without conformance vectors.
- No parser dependency is added to production.
- No optional scientific package is required for PR0.

## 11. Acceptance gate for parser test design

Before implementation:
- every positive grammar fixture has a concrete expected record;
- every negative fixture has an exact finding code;
- each extractor has positive and negative coverage;
- generated test templates are recognized without execution;
- cross-file invariants cover all 111 raw registrations;
- no parser test imports src.engines or scripts.audit_engine_dependencies;
- source spans and Unicode are preserved;
- test output distinguishes complete, partial, failed and unknown;
- no dummy engine/topic fixtures are introduced.

## 12. Next batch

**Batch 266 — PR0 Static Parser Output Contract, Finding Code Registry and Error Precedence.**

- Define exact record and finding code names/types.
- Resolve how one source defect affects multiple dependent records without duplicate noise.
- Define stable finding IDs and deterministic ordering.
- Define error precedence: source integrity, syntax, grammar, identity, parity, then count.
- Documentation-only; no tests or implementation until owner approval.

## 13. Source evidence

- tests/test_engine_regression_200.py — SHA 274753439b426dd227dc758f7b29ca58cb1c562c.
- tests/test_subject_engine_capability_matrix.py — SHA cb4f2c9dfeade61b1159cb5dc80d9a144aadb279.
- scripts/audit_engine_dependencies.py — SHA fa2576f3b801b96ca4852fd3dfc4eb55410f5ade.
- Current main baseline — 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.

No tests, fixtures, parser, dependency, CI, source, API, database, migration, merge or deployment changed.
