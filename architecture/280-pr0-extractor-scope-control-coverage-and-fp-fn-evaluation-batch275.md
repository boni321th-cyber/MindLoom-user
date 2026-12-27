# PR0 Extractor Scope Control, Unsupported Syntax Coverage and False-Positive/Negative Evaluation Plan — Batch 275

**Document ID:** MINDLOOM-ARCH-280  
**Research batch:** 275  
**Status:** IN_RESEARCH / DRAFT — evaluation protocol; no parser or fixtures created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 252–279

---

## 1. Executive result

A static parser cannot claim completeness merely because it emitted the expected number of records. It must also prove that every structurally relevant candidate node in its declared source scope was discovered and classified.

The evaluation model has four separate questions:
1. **Scope completeness:** did the source manifest include every required file?
2. **Candidate discovery:** did broad AST scanning find every relevant declaration/registration/route/validator/test candidate?
3. **Resolution correctness:** were extracted values mapped to the right literal/symbol/pattern without executing code?
4. **Semantic completeness:** were all expected records and cross-file relationships accounted for?

A candidate node that is surfaced as unresolved is not silently lost. It prevents COMPLETE status where required, but it is different from a false negative. A source declaration not surfaced at all is a false negative and blocks the report.

"Coverage" means coverage of the explicitly defined extractor-relevant syntax, not semantic understanding of every Python AST node.

## 2. Scope boundaries

### 2.1 Required source scope
- 33 fixed application source files from Document 276.
- Every regular Git-tree path under tests/ with basename test_*.py.
- Exact source commit, Git tree, modes, blob IDs and raw SHA-256.
- Explicitly versioned extractor configuration EX01–EX18.

### 2.2 Out-of-scope source
- Frontend TypeScript/JavaScript;
- deployment and infrastructure code;
- non-test scripts except explicitly designated parser negative controls;
- arbitrary Python modules outside the 33-file source set;
- runtime registry state and imported module objects;
- CI log text as source declarations;
- live provider/database state.

Out-of-scope does not mean irrelevant to the product. It means the PR0 static inventory makes no completeness claim about those layers.

### 2.3 Scope drift
- Any added/deleted/renamed required application path changes the fixed manifest.
- Any added/deleted/renamed tests/test_*.py path changes the dynamic test-source-set digest.
- New relevant file outside the manifest is reported only if the tree drift policy explicitly scans the relevant parent directory.
- No broad recursive "all Python files" claim is allowed.

## 3. Candidate discovery before extraction

Each extractor must have a broad candidate detector separate from its exact resolver.

Examples:
- EX03 candidate detector finds every Call node whose callee terminal name is CapabilitySpec or whose parent/ancestor invokes declare_capability.
- EX04 candidate detector finds every call to register_discipline_capabilities, every local assignment named capabilities in that function, every tuple in its registration dictionary and every CapabilitySpec call in its registration loop.
- EX01 candidate detector finds all assignments to _ENGINE_MODULES and _CORE_ENGINE_FACTORIES, all dict comprehensions in the relevant module and all references to _factory.
- EX07 candidate detector finds every assignment to _ENGINE_CONTRACTS and every nested dict/set/call in its value.
- EX10 candidate detector finds all if/elif comparisons involving Name("capability") in EngineOutputValidator.validate.
- EX11/EX12 candidate detectors find every assignment to LessonRequest.subject and every subject-membership IfExp in the relevant API function.
- EX13–EX17 candidate detectors find route/execute calls, known helper calls, literal cases lists, registration templates and test-method definitions across the full test-source set.

Candidate detection should be intentionally broader than the exact accepted grammar. It may produce false candidate warnings, but it must not silently miss a new source pattern.

## 4. Candidate classification ledger

Every candidate AST node must be assigned exactly one terminal classification:

| Classification | Meaning | Counts as discovered? | Can support COMPLETE? |
|---|---|---:|---:|
| RESOLVED_R0 | Exact literal | yes | yes |
| RESOLVED_R1 | Exact local symbol | yes | yes |
| RESOLVED_R2 | Exact versioned pattern | yes | yes |
| PARTIAL_R3 | Some fields/edges unresolved | yes | no for required record |
| DYNAMIC_R4 | Dynamic runtime expression | yes | no for required record |
| UNSUPPORTED_R5 | AST form outside grammar | yes | no for required record |
| EXCLUDED_WITH_REASON | Explicitly outside extractor scope | yes | only if scope rules permit |
| NOT_A_CANDIDATE | Candidate detector false alarm, with reason | yes | yes after adjudication |

There must be no "ignored", "skipped" or unclassified candidate status.

A source file parse failure prevents candidate discovery for that file and marks all dependent extractor checks NOT_EVALUATED.

## 5. Completeness metrics

### 5.1 Scope coverage
[
C_{scope} = rac{	ext{required manifest files acquired and hash-verified}}
{	ext{required manifest files expected}}
]

Required for COMPLETE: 100%.

### 5.2 Candidate classification coverage
[
C_{candidate} = rac{	ext{candidate nodes assigned a terminal classification}}
{	ext{all candidate nodes discovered by broad detectors}}
]

Required for COMPLETE: 100%; unclassified candidate count must be zero.

### 5.3 Resolved-record coverage
[
C_{resolved} = rac{	ext{fully resolved required records}}
{	ext{manually adjudicated required records}}
]

Required for COMPLETE on the audited baseline: 100%.

### 5.4 Gold precision and recall
Let:
- TP = extracted resolved record exactly matches a manually reviewed source record;
- FP = extracted resolved record has no corresponding source record or wrong field/owner;
- FN = manually expected relevant record is not emitted as resolved or unresolved candidate evidence.

[
Precision = rac{TP}{TP+FP}, quad Recall = rac{TP}{TP+FN}
]

For the finite baseline gold set:
- FP target = 0;
- FN target = 0;
- precision = 100%;
- recall = 100%.

An explicit unresolved candidate is not a false negative, but it blocks completeness if the record is required. It is reported separately as unresolved coverage.

### 5.5 Unsupported syntax rate
[
U = rac{	ext{required candidates classified PARTIAL/DYNAMIC/UNSUPPORTED}}
{	ext{all required candidates}}
]

No arbitrary target of zero is imposed. Every unsupported construct must be visible, and any required unsupported construct makes the report PARTIAL.

### 5.6 Metric limitations
A 100% candidate classification score does not prove that the candidate detector itself is complete. Candidate discovery therefore requires an independently reviewed gold inventory of source locations for the baseline.

## 6. Baseline gold inventory

The first approved parser implementation must be evaluated against a manually reviewed, source-span-bound gold inventory for:

| Group | Expected baseline |
|---|---:|
| Subject factories | 25 |
| Subject aliases | 19 |
| Direct declarations | 27 |
| Shared registrations | 31 |
| Inherited base templates | 2 |
| Inherited subject expansions | 50 |
| Global shared tools | 3 |
| Router entries | 69 |
| Router allowed subjects | 28 |
| Validator subject IDs | 19 |
| Validator shared branches | 3 |
| API request subject values | 27 |
| Persisted canonical subjects | 25 |
| Direct matrix rows | 55 |
| Regression templates | 8 |
| Regression generated cases represented by templates | 200 |
| Shared handler test methods | 36 |
| Metamorphic test references | 8 |

Gold records must include:
- source path;
- pinned blob SHA and raw SHA-256;
- source start/end byte offsets;
- exact semantic identity;
- expected record kind;
- expected relationship edges;
- reviewer decision and review status.

The gold inventory is a review artifact, not fabricated test data. It must be created by reading the actual pinned source, not by copying the parser's own output.

## 7. False-positive evaluation

A false positive occurs when the parser claims a resolved value that the source does not establish.

Mandatory FP checks:
- handler Name resolves to wrong or shadowed function;
- duplicate definition incorrectly treated as unique;
- inherited capability expanded to a subject without proven inheritance;
- shared registration assigned to wrong subject due loop target mismatch;
- router set() or set literal parsed with wrong required/optional order;
- API regex parser accepts a non-anchored or more complex pattern;
- API persistence mapping default incorrectly inferred;
- test helper call classified as execution when helper does not forward all arguments;
- test name/string classified as execution;
- regression loop count multiplied incorrectly;
- generated test method count confused with template count;
- validator branch string extracted from nested unrelated condition;
- alias chain resolved through a dynamic reassignment.

Acceptance: every resolved baseline record is manually checked against its source span; zero false positives.

## 8. False-negative evaluation

A false negative occurs when a relevant source declaration/candidate is absent from both resolved and unresolved report entries.

Mandatory FN checks:
- new CapabilitySpec call inserted in a direct engine;
- shared registration tuple added to the dictionary;
- one subject module changes its helper call;
- new alias added to _ALIASES;
- new subject added to _ENGINE_MODULES;
- router entry added/removed;
- validator ID added/removed;
- API subject alternation changed;
- API persistence set changed;
- new test route call added;
- test helper changed from direct forwarding to transformed arguments;
- regression template added;
- test file added under tests/;
- relevant registration moved into a conditional or function alias.

Acceptance: all manually enumerated baseline candidates are present; unsupported changes are surfaced as unresolved; zero silent omissions.

## 9. Mutation-based evaluation

Mutation fixtures are synthetic source snippets only; they do not alter the repository.

| Mutation | Expected parser response |
|---|---|
| Add literal subject factory | new factory record + count drift |
| Duplicate alias key | duplicate-key finding; no silent overwrite |
| Replace literal ID with f-string | unresolved candidate |
| Add **kwargs to CapabilitySpec | unsupported constructor binding |
| Change direct lambda to lambda: handler() | dynamic handler unresolved |
| Change shared loop target order | EX04 pattern mismatch |
| Replace tuple registration with call result | unresolved shared row |
| Replace router set() with set comprehension | unresolved router contract |
| Change API regex to nested group/quantifier | EX11 unsupported pattern |
| Add computed member to API IfExp set | EX12 unresolved mapping |
| Change test helper to transform capability argument | helper forwarding rejected |
| Change test name only | no execution record added |
| Add regression range(20) | template expansion metadata 20, baseline drift |
| Add a test_*.py file | test source-set drift |
| Remove a required source blob | fatal source integrity failure |
| Change source bytes without updating expected hash | fatal hash mismatch |

Mutations must be isolated and each test must assert exact finding code, source span, extractor ID and report status.

## 10. Independent review protocol

- Reviewer A manually inventories source candidates from pinned raw blobs without running the parser.
- Reviewer B reviews parser output against those candidates and independently checks every resolved record.
- Any disagreement is recorded as a gold-set dispute, not auto-resolved by majority or parser output.
- A third reviewer is required only for unresolved ownership/semantics disputes; this is a review control, not a production correctness certification.
- Gold-set changes are versioned and require source-span evidence.
- The parser's output must not be used as the sole basis for creating its own gold set.

## 11. Extractor-specific coverage table

| Extractor | Candidate detector scope | Required terminal classification |
|---|---|---|
| EX01 | _ENGINE_MODULES, _CORE_ENGINE_FACTORIES, _factory references | every mapping/comprehension node |
| EX02 | _ALIASES, _GLOBAL_AI_SUBJECTS | every key/value/member |
| EX03 | CapabilitySpec/declare_capability calls in 14 modules | every candidate constructor |
| EX04 | registration helper dictionary, tuple rows, loop and call | every row/call/loop |
| EX05 | base class declarations, engine inheritance and overrides | every base/subject edge |
| EX06 | EngineCapability constructors and registry.register calls | every definition/registration |
| EX07 | _ENGINE_CONTRACTS nested maps and set() calls | every contract/capability entry |
| EX08 | _ALLOWED_SUBJECTS assignment | every member |
| EX09 | _SUBJECT_ENGINE_CAPABILITIES assignment | every member |
| EX10 | capability == literal branches in validate | every branch candidate |
| EX11 | LessonRequest.subject and Field(pattern=...) | every subject pattern candidate |
| EX12 | subject membership IfExp in API persistence code | every candidate IfExp |
| EX13 | GlobalCore.route/execute and recognized helper calls in tests | every execution candidate |
| EX14 | _register loops and template calls | every template/loop |
| EX15 | run_tool/fail_tool calls and shared test methods | every shared test candidate |
| EX16 | metamorphic test methods/properties | every candidate test method |
| EX17 | optional adapter tests and skip/success branches | every optional test candidate |
| EX18 | import/import-from nodes in parser package and scanned sources | every import node |

## 12. Completion rules

A report can be COMPLETE only if:
- source scope is complete and hash-verified;
- every candidate node has a terminal classification;
- all required baseline records are resolved;
- no unresolved required syntax remains;
- every cross-file relationship is resolved or explicitly not required;
- all expected counts and path-set digests reconcile;
- all baseline gold records match;
- no false positives or false negatives remain;
- report schema and JCS digest gates pass.

If a candidate is unsupported but fully surfaced, the report is PARTIAL, not FAILED. If the parser silently omits it, the report is FAILED due to incomplete candidate coverage.

## 13. Open questions

- Whether two independent human reviewers can complete the full 111-row gold inventory in one review cycle.
- Whether the test-source set requires separate subgroups for unit, integration and optional dependency tests.
- Whether test helper forwarding should remain one-level only or support two-level wrappers; default is one level.
- Whether source comment/docstring contradictions should be part of PR0 candidate review or a later documentation audit.
- Exact count of test_*.py paths remains unknown until Git tree preflight.

## 14. Next batch

**Batch 276 — PR0 Candidate Discovery Grammar and Broad AST Sweep: Preventing Silent Omission.**

- Define broad detector rules and candidate-node inventories independently from exact extractors.
- Specify function/class scope discovery and assignment shadowing.
- Define how new/unrecognized source patterns surface without false-positive flooding.
- Specify a source coverage matrix and candidate ledger.
- Documentation-only; no parser, tests, fixtures or CI changes.
