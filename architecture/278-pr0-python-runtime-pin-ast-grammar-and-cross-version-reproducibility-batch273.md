# PR0 Parser Runtime Version Pin, AST Grammar Compatibility and Cross-Version Reproducibility — Batch 273

**Document ID:** MINDLOOM-ARCH-278  
**Research batch:** 273  
**Status:** IN_RESEARCH / DRAFT — runtime and grammar policy; no parser or CI changes authorized  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 253, 269, 272 and 277

---

## 1. Executive result

The exact GitHub Actions Python job for main commit 58b2f5a... ran **CPython 3.12.16**. This provides a concrete, evidence-backed baseline for PR0.

**Recommended canonical parser runtime:** CPython 3.12.16, pinned exactly for the first report-producing PR0 job. This is a proposal, not an implementation approval.

The parser must bind three separate versions:
1. Python runtime version — exact implementation and patch (for example, CPython 3.12.16).
2. Python grammar/AST contract — CPython 3.12 AST grammar.
3. MindLoom extractor grammar — versioned rules for the exact source patterns the parser recognizes.

The parser must not assume AST shape is stable across Python minor versions. Python 3.12 introduced type-parameter AST fields and PEP 701 f-string grammar; Python 3.13 changed selected AST fields and parser APIs; Python 3.14 added TemplateStr and Interpolation nodes and removed several deprecated legacy node classes.

Do not generate a canonical production report using a moving Python version such as "3.12" without recording the resolved patch. Do not rely on feature_version as a substitute for running the pinned interpreter.

## 2. Exact source evidence: CI runtime

GitHub Actions run: 51945077672  
Python job: 160604096997  
Source commit: 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

The job log explicitly reports:
- setup-python requested python-version 3.12;
- successfully set up CPython 3.12.16;
- pythonLocation: /opt/hostedtoolcache/Python/3.12.16/x64.

This evidence is stronger than inferring the runtime from requirements or the workflow label. It binds only the historical CI run; the PR0 job must record its own resolved Python version.

## 3. Python AST changes relevant to MindLoom

### 3.1 Python 3.12

Relevant changes:
- PEP 695 adds the type statement and ast.TypeAlias.
- FunctionDef, AsyncFunctionDef and ClassDef gain a type_params field.
- TypeVar, ParamSpec and TypeVarTuple AST nodes are introduced for generic syntax.
- PEP 701 formalizes f-string parsing, permitting same-quote reuse, multiline expressions, comments, backslashes and Unicode escapes inside replacement fields.
- Existing f-string AST representation still uses JoinedStr and FormattedValue for ordinary f-strings.

Implication:
- Python 3.12 is the correct canonical baseline because it matches the audited CI environment and can parse the source syntax under the same grammar.
- Extractors must not assume FunctionDef/ClassDef fields are identical to Python 3.11.
- F-string expressions must be treated as syntax, not evaluated or string-interpolated.
- TypeAlias/type_params constructs are unsupported unless explicitly added to the extractor grammar; they must be reported rather than silently skipped.

### 3.2 Python 3.13

Relevant changes documented by Python:
- ast._field_types is added in 3.13.
- TypeVar/ParamSpec/TypeVarTuple default_value fields are added or changed.
- ast.parse gains optimize support.
- ast.dump gains show_empty.
- feature_version minimum support and behavior are updated.

Implication:
- Do not rely on ast._field_types in a parser intended to be compatible with 3.12.
- Do not use ast.dump output as a stable machine contract; field display can change.
- Do not pass 3.13-only ast.parse parameters into the 3.12 canonical runtime.
- A 3.13 compatibility run must compare semantic extracted records, not assume identical AST object representations.

### 3.3 Python 3.14

Relevant changes documented by Python:
- ast.TemplateStr and ast.Interpolation are added for template string literals.
- Several deprecated legacy AST classes (Num, Str, Bytes, NameConstant and Ellipsis) are removed; Constant is the supported representation.
- ast.compare is added.
- AST repr/dump behavior evolves.

Implication:
- Never reference legacy constant node visitor methods; use ast.Constant.
- A 3.14 parser must explicitly classify TemplateStr/Interpolation if such syntax appears in a required extractor context.
- Do not treat TemplateStr as an ordinary JoinedStr without a reviewed grammar rule.
- The canonical PR0 parser must not silently switch to 3.14.

### 3.4 Later Python versions

Python 3.15 continues evolving AST APIs and fields. PR0 must use an explicit compatibility matrix rather than assuming newer Python is automatically safer or more accurate.

## 4. Canonical parser invocation contract

Proposed canonical invocation:
- CPython implementation only;
- exact version 3.12.16;
- source input decoded as strict UTF-8 under Document 277;
- ast.parse with mode="exec";
- type_comments=False unless a reviewed extractor explicitly needs type comments;
- no optimization flags;
- no compile(), eval(), exec(), ast.unparse() or ast.literal_eval();
- no imports of MindLoom modules;
- no AST-to-bytecode compilation;
- no source rewriting or normalization.

The parser uses the interpreter's native 3.12 grammar. feature_version is not required for the canonical run. If it is used in a compatibility experiment, it must be recorded and labelled best-effort only.

Python's documentation explicitly warns that feature_version is a best-effort parse attempt and does not guarantee behavior identical to running the corresponding Python version. It also warns that ast.parse success does not prove source code is compilable or that scoping checks pass, and that sufficiently large/complex source can crash the interpreter.

PR0 is a declaration inventory, not a Python compiler or runtime correctness checker. AST parse success must not be represented as application code validity.

## 5. Version identity model

### 5.1 Parser identity fields

Required:
- parser_name;
- parser_implementation_version;
- python_implementation;
- python_version_full;
- python_major_minor;
- python_grammar_family;
- ast_module_contract_digest;
- extractor_grammar_version;
- extractor_config_digest;
- source_encoding_policy_version;
- source_span_mapping_version;
- report_schema_version;
- jcs_library_version.

### 5.2 Independent version domains

| Version | Change when | Does not imply |
|---|---|---|
| Python runtime | Python patch/minor changes | extractor rules changed |
| Python grammar family | Python language/AST grammar changes | report schema changed |
| AST node contract digest | used AST class fields change | source files changed |
| Extractor grammar | accepted source patterns change | JSON report schema changed |
| Report schema | serialized fields/enums/meaning change | Python grammar changed |
| JCS algorithm/library | canonicalization contract changes | AST extractor changed |

A Python runtime upgrade must not silently increment the extractor grammar. A report schema change must not silently alter source extraction rules.

### 5.3 AST contract fingerprint

Build a deterministic fingerprint from the explicit allowlisted AST node classes used by the extractors and their _fields sequence, sorted by class name. Do not depend on _field_types, which is unavailable in 3.12.

The fingerprint is an environment receipt, not a replacement for tests. It helps detect runtime AST shape changes before a parser upgrade is accepted.

## 6. Cross-version compatibility policy

### 6.1 Canonical report production
- CPython 3.12.16 only for the first approved PR0 report-producing job.
- Exact runtime version is part of parser identity and the execution receipt.
- A new patch version requires the parser golden suite and a reviewed lock/toolchain update.
- A new minor version requires a separate compatibility audit and explicit canonical-runtime upgrade decision.
- No automatic "latest 3.12" or "latest stable Python" selector for canonical report generation.

### 6.2 Shadow compatibility jobs
After PR0 is approved, optional non-publishing shadow jobs may run the same pinned source bytes under:
- Python 3.13.x;
- Python 3.14.x after explicit grammar fixture support is added.

Shadow jobs:
- never publish the canonical report;
- never overwrite the canonical artifact;
- compare normalized semantic records, relationships, unresolved constructs and invariants;
- exclude runtime version and AST contract fingerprint from the semantic comparison projection;
- report every difference as AST_COMPATIBILITY_DRIFT;
- do not silently update golden outputs.

### 6.3 Upgrade procedure
1. pin a proposed new exact Python patch/minor;
2. run AST grammar fixture suite;
3. run source-span Unicode/CRLF fixtures;
4. run all 33 fixed source files and full test-source set against the same commit;
5. compare extracted record identities and relationships;
6. compare unresolved constructs and count invariants;
7. compare source spans and span hashes;
8. inspect all differences manually;
9. update AST contract fingerprint and parser identity;
10. obtain separate approval before changing the canonical runtime.

## 7. Extractor grammar compatibility matrix

| Source construct | Python 3.12 canonical | 3.13 shadow | 3.14 shadow |
|---|---|---|---|
| Literal dict/list/tuple | supported per extractor grammar | compare | compare |
| Simple assignment | supported per extractor grammar | compare | compare |
| FunctionDef/ClassDef | supported; type_params field present | compare new fields | compare |
| f-string JoinedStr/FormattedValue | syntax only; never evaluate | compare | compare |
| PEP 701 nested/same-quote f-string | parse under 3.12; unresolved unless explicit grammar | compare | compare |
| PEP 695 TypeAlias | unresolved unless explicitly supported | compare field changes | compare |
| TemplateStr/Interpolation | not part of 3.12 grammar | not expected | explicit unresolved/new grammar |
| Legacy Num/Str/Bytes visitors | prohibited; use Constant | prohibited | classes removed |
| ast._field_types | do not use | available but not canonical | available |
| ast.unparse | prohibited | prohibited | prohibited |
| ast.literal_eval | prohibited for source extraction | prohibited | prohibited |

## 8. Determinism and reproducibility tests

### Same-runtime repeatability
- two fresh CPython 3.12.16 processes;
- different PYTHONHASHSEED values;
- same exact Git blob bytes;
- same parser config and dependency lock;
- identical normalized record/relationship/unresolved/invariant arrays;
- identical report canonical bytes and report-content digest.

### Cross-version semantic comparison
- 3.12.16 vs 3.13.x shadow;
- same exact source commit and blob bytes;
- compare semantic projection excluding runtime/AST fingerprints;
- any semantic difference blocks upgrade review.

### Patch upgrade comparison
- 3.12.16 vs proposed 3.12.x patch;
- AST node contract fingerprint may change;
- source spans and record identity must remain equal unless the parser behavior change is explicitly justified;
- report-content digest may change because parser identity changed; this is expected and must be recorded.

## 9. Failure policy

- Runtime version not exactly pinned → canonical report generation blocked.
- Python major/minor differs from canonical runtime → no canonical report.
- Unsupported AST node appears in a required extraction context → unresolved finding and PARTIAL.
- AST class field set changes → parser contract drift; block until reviewed.
- feature_version used as a substitute for runtime pin → invalid parser configuration.
- AST parse success treated as proof of compilability → invalid report claim.
- ast.unparse/literal_eval/compile/exec invoked → static parser safety failure.
- Cross-version semantic output differs → compatibility drift; do not choose whichever result looks more complete.

## 10. Acceptance matrix

- [ ] Canonical runtime pinned to CPython 3.12.16.
- [ ] Exact version is emitted in parser identity and execution receipt.
- [ ] ast.parse options are explicit and recorded.
- [ ] No ast._field_types dependency in canonical code.
- [ ] No legacy constant visitors; use ast.Constant.
- [ ] PEP 695/701 syntax fixtures are documented and tested.
- [ ] Python 3.14 TemplateStr/Interpolation are explicitly detected in compatibility tests.
- [ ] AST contract fingerprint is deterministic.
- [ ] Python 3.13/3.14 jobs are shadow-only and non-publishing.
- [ ] Cross-version comparisons use semantic projection, not full report digest.
- [ ] Runtime upgrade requires explicit review and owner approval.

## 11. References

- Python 3.12 AST and grammar changes: https://docs.python.org/3.12/library/ast.html
- Python 3.12 PEP 695 and PEP 701 changes: https://docs.python.org/3.12/whatsnew/3.12.html
- Python 3.13 AST documentation: https://docs.python.org/3.13/library/ast.html
- Python 3.14 AST documentation: https://docs.python.org/3.14/library/ast.html
- Current Python AST documentation, including feature_version limitations and crash warnings: https://docs.python.org/3/library/ast.html

## 12. Next batch

**Batch 274 — PR0 AST Extractor Grammar: Literal Resolution, Unsupported Syntax and Confidence Classification.**

- Define the exact supported AST patterns for all EX01–EX18 extractors.
- Separate literal-only resolution from partial/static-symbol resolution and dynamic/unresolved syntax.
- Define how f-strings, lambdas, aliases, imported symbols, decorators and conditional registrations are classified.
- Specify node-level fixtures and extractor confidence rules.
- Documentation-only; no parser, tests, dependencies or CI changes.
