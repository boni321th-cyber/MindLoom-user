# D-01 Field-Level String, Date, Enum, Array/Matrix and Parser-Grammar Contract Matrix — Batch 394

**Document ID:** MINDLOOM-ARCH-399  
**Research batch:** 394  
**Status:** IN_RESEARCH / DRAFT — nonnumeric field contract audit; no models/tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 382, 386–398  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

This batch maps nonnumeric field contracts across the 111 identities:
- text length, normalization, Unicode and allowed characters;
- dates, ISO parsing and calendar conventions;
- enums and case normalization;
- array/matrix cardinality and ordering;
- nested object shape;
- expression/parser grammars and AST limits.

A critical date finding: History handlers use Python date.fromisoformat with a maximum string length, not an exact YYYY-MM-DD regex. Python 3.11+ accepts basic dates such as 20191204 and ISO week dates such as 2021-W01-1 in addition to YYYY-MM-DD. The contract must either preserve that behavior explicitly or introduce a strict canonical date format in a versioned change. [1]

A critical parser finding: Python static analysis checks its AST node count after ast.parse; the source-character cap is applied before parse, but deeply nested input can still stress the parser before the node limit is checked. Graph expression still uses SymPy parse_expr/lambdify and remains blocked.

## 2. String and text contract matrix

| Contract group | Field | Current accepted shape | Normalization | Source limits |
|---|---|---|---|---|
| inherited query | query | nonempty string | strip; casefold/tokenize for matching | 4,096 chars |
| Bangla/English text_profile | text | nonempty string | strip; lexical tokenization; English may use spaCy | 20,000 chars |
| Biology DNA | sequence | string, alphabet A/C/G/T/N after normalization | remove all whitespace, uppercase, replace U with T | 1..2,000,000 chars |
| Chemistry molecule | smiles | handler stringifies then strips | strip only before RDKit parse | 1..10,000 chars |
| Chemistry reaction | reactants/products members | list/tuple members stringified | formula parsing; no arbitrary source-preserving guarantee | 24 total species; formula max 120 chars |
| Chemistry equilibrium | composition | handler stringifies | Cantera composition parser; exact grammar depends on mechanism | mechanism allowlist; no separate composition length cap found |
| ICT base conversion | value | stringified | base-specific digit validation | 1..4,096 chars |
| ICT Boolean expression | expression | nonempty string | operator translation/canonicalization | 1..160 chars |
| Mathematics linear equation | equation | string | strip and equation parser | <=160 chars |
| Philosophy argument structure | premises/conclusion/inferential_link | nonempty strings | strip | each <=2,000 chars |
| Philosophy propositional expressions | expression/premises/conclusion | nonempty strings | uppercase token grammar | each <=500 chars |
| Law IRAC | issue/rule/application/conclusion | nonempty strings | strip and word split | each <=5,000 chars |
| Law citation | jurisdiction/court/case_name and optional identifiers | nonempty strings | strip | each required/optional text <=240 chars |
| History chronology | event label/source | nonempty strings | strip; source retained as text | label <=240; source <=500 |
| Sociology crosstab | row_field/column_field/category values | nonempty strings | strip; categories sorted in output | field names <=80; category <=120 |
| Arts/design hex | foreground/background/color | hex string | strip and uppercase where applicable | #RRGGBB; max 7 chars |
| Engineering and numeric records | labels/enum fields | only where defined by nested schema | field-specific | source-defined |

### 2.1 Unicode and normalization

- Bangla text tokenization uses a Unicode-aware word regex including Bengali code points.
- English text profile uses Python string/token operations and may use spaCy.
- The current text handlers do not perform a general Unicode NFC/NFKC normalization pass.
- DNA sequence normalization is ASCII-like and intentionally removes whitespace, uppercases and converts U to T.
- Hex colors are uppercased after trimming.
- Query matching casefolds tokens; the original query and normalized query should be separate fields in a future receipt.
- A model must not silently normalize learner prose if the original spelling/diacritics are pedagogically meaningful.
- Unicode normalization, if ever introduced, is a named field-level operation with an explicit compatibility version.

## 3. Enum and token contracts

| Capability/field | Current accepted values | Normalization | Contract rule |
|---|---|---|---|
| statistics distribution | exact allowlist of 16 SciPy names | no family case normalization proven | enum exact match |
| statistics operation | pdf, pmf, logpdf, logpmf, cdf, sf, ppf, isf, stats, interval | strip + lowercase | operation/family compatibility validator |
| hypothesis test | 12 named test families | stringified, strip + lowercase | discriminator enum |
| hypothesis alternative | two-sided, less, greater | lowercase | test-specific allowed subset |
| ICT truth_table.operator | AND, OR, NOT, XOR, NAND, NOR, XNOR | uppercase | operator controls arity |
| Boolean expression tokens | A..Z single-letter variables plus supported operators | expression uppercased for tokenization | restricted grammar; no general Python |
| propositional tokens | single uppercase A..Z variables; NOT/AND/XOR/OR/->/<-> and parentheses | expression uppercased | precedence and associativity are fixed by parser |
| Chemistry mechanism | gri30.yaml, h2o2.yaml, air.yaml | exact allowlist | no arbitrary file path |
| graph functions | x, sin, cos, tan, sqrt, exp, log, abs, pi, e | allowed words checked after normalization | restricted expression language; parser/evaluator still unsafe |
| base_conversion bases | 2, 8, 10, 16 | stringified then int parsed | exact enum |
| English spaCy model | installed model name | stripped; no download | optional model selector; unavailable model falls back |
| MIDI tuning | positive finite concert_a_hz | numeric conversion | no string enum |
| route disposition | LLM_SELECTABLE, STRUCTURED_INPUT_ONLY, INTERNAL_ONLY, BLOCKED | canonical enum | policy, not handler input |

Do not lowercase or uppercase a value unless the source contract already does so or a versioned normalization adapter explicitly adds it.

## 4. Date and calendar contract

### 4.1 Current source behavior

History chronology_audit and timeline_interval_analysis call date.fromisoformat after string conversion/length checks. They do not first enforce an exact YYYY-MM-DD regular expression.

Python documentation records that date.fromisoformat accepts:
- YYYY-MM-DD;
- basic YYYYMMDD;
- ISO week dates such as YYYY-Www-D.

Support changed in Python 3.11; earlier Python versions accepted a narrower format. [1]

Therefore the actual accepted input set is runtime-version-dependent unless the project pins Python and narrows the input grammar.

### 4.2 Recommended V1 canonical format

- Accept only exact YYYY-MM-DD text for public date fields.
- Enforce the exact regex before parsing.
- Parse with a pinned Python runtime and verify calendar validity.
- Reject timestamps, timezone suffixes, reduced-precision dates, compact dates and ISO week dates unless a future contract explicitly supports them.
- Use proleptic Gregorian calendar semantics.
- Do not interpret date-only values as UTC/local timestamps.
- Timeline interval is inclusive/exclusive only as explicitly declared by the handler; current output includes elapsed_days and inclusive_calendar_days, so both must be retained.
- Chronology sorts by parsed date and reports duplicate dates; it does not verify the historical source.

### 4.3 Date fields

| Capability | Date fields | Current validation | Output semantics |
|---|---|---|---|
| history.chronology_audit | events[].date | date.fromisoformat; raw date string max 10 chars | events sorted by parsed date; duplicate dates reported |
| history.timeline_interval_analysis | start_date, end_date | date.fromisoformat; each max 10 chars; end >= start | elapsed_days, elapsed_weeks, inclusive_calendar_days |
| law.legal_citation_completeness | year | text pattern 1500–2199 | citation year is a string, not a date object |

No timezone is required or inferred for these date-only contracts.

## 5. Array, matrix and nested-object cardinality matrix

| Capability | Field | Shape | Cardinality/bounds | Ordering/shape rule |
|---|---|---|---|---|
| chemistry.reaction_balance | reactants/products | list/tuple of formula strings | combined <=24; both nonempty | species order preserved in input/output |
| geography.spherical_polygon_area | coordinates | list of [lat,lon] pairs | 3..10,000 vertices | auto-close ring; reject adjacent duplicates; coordinate order fixed |
| statistics numeric vectors | values/x/y | list/tuple of numbers | descriptive 1..100,000; paired vectors 2..100,000 | order preserved; Pearson equal lengths |
| statistics probability_distribution | x/q | scalar or numeric vector | vector 1..10,000 | scalar output for scalar input; list output for vector |
| statistics hypothesis_test | sample arrays | branch-dependent list/tuple | most 2..100,000; Shapiro 3..5,000 | paired tests require equal lengths |
| statistics hypothesis_test | groups | list of sample vectors | 2..100 groups; each 2..100,000 | group order preserved |
| statistics hypothesis_test | contingency | rectangular integer matrix | chi-square 2..100 × 2..100; Fisher exactly 2×2 | row/column order preserved |
| statistics hypothesis_test | observed/expected | paired vectors | equal length, min 2 | values/expected align by index |
| business_management.discounted_cash_flow | cash_flows | numeric vector | 1..200 | order is period order |
| health_sports_science.session_training_load | sessions | list of objects | 1..500 | session order preserved; duration and RPE per row |
| health_sports_science.weekly_training_load_summary | daily_loads | numeric vector | exactly 7 | weekday ordering must be supplied and documented |
| history.chronology_audit | events | list of event objects | 1..500 | sorted by date; duplicate date list |
| philosophy_ethics.argument_structure | premises | text array | 1..50 | premise order preserved |
| philosophy_ethics.propositional_argument_validity | premises | expression array | 1..10 | premise order preserved |
| political_science.dhondt_seat_allocation | parties | list of party objects | 1..100 | input order breaks exact quotient ties |
| political_science.largest_remainder_allocation | parties | list of party objects | 1..100 | input order breaks equal remainder ties |
| psychology.likert_scale_score | items | list of item objects | 1..200 | item order preserved in scored_items |
| psychology.cronbach_alpha | responses | rectangular numeric matrix | 2..10,000 rows × 2..200 columns | every row same width |
| sociology_anthropology.categorical_crosstab | records | list of objects | 1..10,000 | category rows/columns sorted in output |
| sociology_anthropology.shannon_diversity | counts | object/map | 1..1,000 categories | category keys retained |
| sociology_anthropology.gini_coefficient | values | numeric vector | 2..100,000 | sorted internally for calculation |
| arts_design.palette_contrast_audit | foregrounds | color array | 1..50 | input order preserved in result list |
| EngineOutputValidator | safe_structure lists | nested arrays | <=10,000 items | max depth 8; generic dict <=256 keys |
| SourceGroundedSubjectEngine | passages/pages | list of evidence objects | <=1,000 | passage text <=200,000; page count <=1,000 |

### 5.1 Cardinality does not equal safe memory use

A vector of 100,000 float values may consume more than its JSON byte count after Python object allocation. A matrix of 10,000 × 200 has up to two million cells. The transport byte limit, decoded object memory, normalized model allocation and handler intermediate arrays require separate budgets.

Do not infer a resource budget from list length alone. Measure memory and CPU for each complexity class.

### 5.2 Nested objects

Every nested record must declare:
- required properties;
- optional properties;
- nullable properties;
- unknown-property policy;
- maximum object depth;
- maximum key count;
- per-string limit;
- list/matrix cardinality;
- ordering semantics;
- duplicate-key behavior at transport.

The current handlers often inspect dict keys directly and do not reject all extra properties. V1 public models should forbid undeclared properties unless compatibility evidence requires an explicit adapter.

## 6. Parser and expression grammar matrix

| Capability | Grammar/parser | Current limits | Important risk/decision |
|---|---|---|---|
| ict.boolean_expression_truth_table | Python AST after operator translation; allowed node tuple and single-letter variables | 160 chars; AST <=128; 1..8 variables | ast.parse occurs before node count; length cap reduces but does not eliminate parser-depth concern |
| philosophy.propositional_truth_table | custom recursive-descent parser | expression <=500; 1..8 variables | token count/recursion depth should be explicitly capped |
| philosophy.propositional_argument_validity | same propositional grammar per premise/conclusion | 1..10 premises; each <=500; 1..8 combined variables | truth-table expansion max 256 assignments |
| mathematics.linear_equation | restricted Python AST polynomial grammar | 160 chars; AST <=128; x only; degree 1..4; literal <=1e9 | no eval; exact grammar version required |
| global.safe_arithmetic | restricted Python AST numeric evaluator | 160 chars; constants/intermediates <=1e15; exponent constraints | no explicit AST node cap identified; add depth/node budget |
| graph_engine | graph_spec lexical allowlist then SymPy parse_expr/lambdify | 80 chars; digit runs <=6; allowed words/functions; 240 graph samples | parse_expr uses eval; lambdify uses exec; BLOCKED until replaced/reviewed |
| chemistry reaction formula | custom formula parser plus ChemPy/SymPy solver | formula <=120 chars; nesting depth 32; subscript <=100,000; total species <=24 | backend parser differences; output union |
| computer_science.python_static_analysis | ast.parse on submitted source; AST node count checked after parse | source <=100,000 chars; AST <=20,000; reports <=200 functions/classes | parser can be stressed before AST cap; not code execution/security certification |

### 6.1 Parser design requirements

- Every grammar has a version and explicit token/node/depth/length limits.
- Parse source length/bytes before parser entry.
- Use iterative parsing or explicit recursion depth limits for recursive grammars.
- AST node limits should be enforced during traversal/build where feasible, not only after full parse.
- Reject unsupported tokens and node types with stable error codes.
- Do not call eval, exec, compile, parse_expr or lambdify on learner-controlled input.
- Do not claim a parser is safe merely because input characters are filtered.
- The graph path remains blocked until its evaluator boundary is corrected or explicitly isolated and reviewed.

## 7. String/date/array normalization policy

- Raw input is preserved only in the request's privacy-protected execution context; normalized values are separate.
- Text stripping, case folding, uppercasing, whitespace deletion, DNA U→T, color normalization and operator normalization are explicit named transformations.
- Date parsing must use one canonical V1 format independent of Python minor version.
- Array order is preserved unless the handler explicitly sorts; sorted outputs must state the sort key.
- Matrix row/column order is meaningful; rectangularity is checked before computation.
- Dictionary/object key order is not a domain ordering mechanism; category outputs must use a deterministic sort rule where order is presented.
- Duplicate array entries are rejected only where source semantics require uniqueness (party names, duplicate chemical formulas, etc.); otherwise duplicates remain meaningful observations.

## 8. Source-derived contract gaps

| ID | Severity | Finding |
|---|---|---|
| STR394-01 | HIGH | date.fromisoformat plus max-length check accepts more than canonical YYYY-MM-DD on modern Python |
| STR394-02 | HIGH | chronology source is only bounded text; no URL/source identity or source existence validation |
| STR394-03 | HIGH | Python static-analysis AST node cap is applied after ast.parse |
| STR394-04 | BLOCKER | graph parser/evaluator uses parse_expr/lambdify eval/exec path |
| STR394-05 | HIGH | propositional recursive parser needs explicit recursion/token budget |
| STR394-06 | HIGH | ICT Boolean AST cap is checked after parse |
| STR394-07 | HIGH | shared nested objects need unknown-property and duplicate-key policy |
| STR394-08 | HIGH | 2M-cell Cronbach matrix needs measured byte/memory budget |
| STR394-09 | HIGH | weekly_training_load_summary has seven values but no weekday labels/order field |
| STR394-10 | MEDIUM | text normalization is inconsistent across handlers and not globally versioned |
| STR394-11 | MEDIUM | category and party tie/order semantics must be represented in output metadata |
| STR394-12 | MEDIUM | no universal maximum nested JSON depth is enforced at transport |

## 9. Acceptance gates

- [ ] Every string field has type, normalization, max characters and max bytes.
- [ ] Unicode normalization is explicit; no hidden NFC/NFKC.
- [ ] Date fields use one canonical V1 format and pinned parser semantics.
- [ ] Every enum has exact allowed values and case-normalization policy.
- [ ] Every array/matrix has min/max cardinality and shape rules.
- [ ] Every nested object has required/optional/nullable/extra-property rules.
- [ ] Array ordering and tie-break behavior are explicit.
- [ ] Every expression grammar has token/node/depth/length bounds.
- [ ] Parser limits are enforced before expensive evaluation.
- [ ] No learner-controlled eval/exec/parse_expr/lambdify path remains enabled.
- [ ] Transport depth/byte limits and decoded memory budgets are separate.
- [ ] Source fields are not mistaken for verified authoritative citations.

## 10. Research references

1. Python datetime.date.fromisoformat documentation: supports YYYY-MM-DD, YYYYMMDD and ISO week dates; support broadened in Python 3.11: https://docs.python.org/3/library/datetime.html#datetime.date.fromisoformat
2. Python AST documentation and parser behavior: https://docs.python.org/3/library/ast.html
3. SymPy parse_expr and lambdify safety warnings: https://docs.sympy.org/latest/modules/parsing.html and https://docs.sympy.org/latest/modules/utilities/lambdify.html

## 11. Status and next batch

D-01 remains PENDING. Text, date, enum, array/matrix and parser grammar boundaries are mapped. The date parser's accepted format is Python-version-dependent; expression parsers require explicit resource bounds; graph_engine remains blocked on its eval/exec path. No models, validators, source, tests, dependencies, API, database, migration, PR, merge or deployment changed.

**Next Batch 395 — D-01 Output Model Union, Error Variant and Serialization Contract for All 111 Identities.**

- Define success/failure output unions and nullability across all 111 identities.
- Reconcile actual output keys, dynamic variants and nested object structures.
- Specify output size/depth/serialization limits and unknown-key handling.
- Separate handler return, registry envelope, validator receipt and learner display payload.
- Documentation-only; no output model code or tests created.
