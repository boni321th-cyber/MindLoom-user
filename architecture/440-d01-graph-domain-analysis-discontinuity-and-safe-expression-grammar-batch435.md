# D-01 Graph Domain Analysis, Discontinuity Segmentation and Safe Expression Grammar — Batch 435

**Document ID:** MINDLOOM-ARCH-440  
**Research batch:** 435  
**Status:** IN_RESEARCH / DRAFT — safe grammar and domain-analysis specification; no parser or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 431–439  
**Decision:** Strict continuous-domain GraphLesson v1 proposed; parser and domain rules PENDING owner approval

---

## 1. Executive result

The current graph input boundary is a string cleaner followed by SymPy parse_expr and lambdify. It uses an allowlist of names and characters, but it does not define a complete language grammar, does not analyze the function's domain over the requested interval, and catches many failures as a generic None result.

The source has one important bound that must be preserved accurately: exponent syntax is already restricted to a signed one-digit integer (including a parenthesized form), so the maximum absolute exponent accepted by that regular expression is 9. Numeric digit groups are separately limited to six digits. However, the source still has no explicit AST-node count, parenthesis-depth or operator-count contract.

The main mathematical safety issue is different: the accepted grammar includes division and tan, while the graph is sampled at finitely many points and emitted as one continuous curve. A pole between samples can be missed. The graph should not connect across a discontinuity simply because all sampled y values happen to be finite.

**Recommendation:** implement a dependency-independent, bounded expression AST and conservative domain analyzer. For GraphLesson v1, require the function to be real-valued and continuous over the entire requested closed interval. If the analyzer cannot prove that condition, reject with a specific domain status. Segmented curves can be a later version after the interval/segmentation algorithm has independent evidence.

No parser, source, tests, dependency, frontend, CI, worker or deployment changes are authorized by this document.

## 2. Current source grammar: exact facts

The current graph_spec cleaner:
- coerces the supplied value to text;
- converts caret to double-asterisk exponentiation;
- normalizes Unicode minus, multiplication and division symbols;
- converts uppercase X to lowercase x;
- if any equals sign is present, takes the substring after the first equals sign without validating the left-hand side;
- trims whitespace;
- rejects empty strings and strings longer than 80 characters;
- rejects characters outside ASCII letters, digits, +, -, *, /, parentheses, dot and whitespace;
- allows only x, sin, cos, tan, sqrt, exp, log, abs, pi and e as identifier tokens;
- rejects any contiguous digit group longer than six digits;
- rejects chained exponent syntax;
- allows an exponent only when it matches a signed one-digit integer, optionally parenthesized;
- rejects more than two occurrences of a parenthesized-base exponent marker;
- then calls SymPy parse_expr with standard transformations, implicit_multiplication_application and convert_xor.

This is not yet a formal grammar. The meaning of implicit multiplication and function application is delegated to SymPy's transformation behavior.

### 2.1 Correct exponent boundary

The exponent check is effectively limited to -9 through 9. Do not describe the current parser as allowing arbitrary six-digit exponents. The remaining complexity gaps are AST depth, token/operator count, nested syntax, symbolic expansion cost and domain analysis.

### 2.2 Input semantics that must be made explicit

- Is an optional equation prefix allowed only when the left side is y?
- Is an expression without an equals sign allowed?
- Are multiple equals signs rejected?
- Is uppercase X an alias for x?
- Are Unicode minus/multiply/divide characters normalized?
- Is implicit multiplication such as 2x accepted?
- Are parenthesized products such as (x+1)(x-1) accepted?
- Is implicit function application such as sin x accepted, or must it be sin(x)?
- Are decimal literals allowed with up to six digits before and after the decimal separately?
- Is scientific notation rejected because e is a mathematical constant?
- Are function names case-sensitive?

These questions must be decided by a compatibility corpus before replacing the current parser. Do not silently change valid learner syntax.

## 3. Proposed dependency-independent AST grammar

Use a small tokenizer and Pratt/precedence parser. Do not use Python eval, exec, compile, ast.literal_eval, SymPy parse_expr or a generated-code parser to interpret learner text.

### 3.1 AST node kinds

| Node | Fields | Allowed |
|---|---|---|
| Number | canonical decimal literal | yes |
| Variable | exact name x | yes |
| Constant | pi or e | yes |
| Unary | plus/minus + child | yes |
| Binary | add/subtract/multiply/divide/power + children | yes |
| Function | allowlisted function name + one child | yes |
| Group | parser-only grouping; removed after parse | yes |
| Attribute | any object attribute | no |
| Index | subscript/indexing | no |
| ArbitraryCall | any non-allowlisted call | no |
| Import/NameLookup | imports, globals, builtins, environment | no |
| String/Boolean/Container | strings, booleans, lists, dicts, tuples | no |
| Comprehension/Lambda | dynamic code | no |

### 3.2 Proposed grammar

A compact v1 grammar:

- expression := sum
- sum := product (("+" | "-") product)*
- product := unary (("*" | "/") unary | approved_implicit_product)*
- unary := ("+" | "-") unary | power
- power := primary ("**" signed_digit)?
- primary := number | x | pi | e | function_call | "(" expression ")"
- function_call := approved_function "(" expression ")"
- signed_digit := optional_sign followed by one digit, optionally enclosed in parentheses

The v1 exponent restriction preserves the current signed one-digit boundary. Chained exponentiation is rejected. The parser must define precedence so -x**2 means -(x**2), and multiplication/division are left-associative.

### 3.3 Implicit multiplication compatibility

The current SymPy transform accepts a broader set of implicit forms than the cleaner documents. Before switching parser:
- enumerate actual learner-facing forms used in docs/tests/examples;
- add positive/negative parser cases for each form;
- define exactly which adjacent tokens imply multiplication;
- distinguish function-name application from multiplication;
- reject ambiguous forms instead of guessing.

At minimum, explicitly test:
- 2x;
- 2(x+1);
- x(x+1);
- (x+1)(x-1);
- pi*x;
- sin(x);
- sin x if compatibility requires it;
- sin(x)cos(x) if supported;
- unknown multi-letter names.

### 3.4 Number grammar

Use decimal literals only for v1:
- digits with optional decimal point and digits;
- leading-dot decimal only if explicitly approved;
- no exponent notation such as 1e-3, because e is also an allowed mathematical constant;
- no underscores, commas, Unicode digits or locale decimal commas;
- each digit run respects the existing six-digit bound unless a new bound is approved.

The canonicalizer must not reinterpret 1e3 as scientific notation or silently as an unrelated implicit product. It must reject ambiguous numeric spelling.

### 3.5 Parser resource limits

Source-derived:
- maximum expression length: 80 characters;
- numeric digit run: at most six digits;
- exponent: signed one digit;
- only one variable and the approved function/constant names.

New limits required:
- maximum token count;
- maximum AST node count;
- maximum parenthesis/function nesting depth;
- maximum operator count;
- maximum number of function nodes;
- maximum normalized expression length after expansion;
- maximum parser wall time.

Candidate values such as 80 AST nodes and 16 nesting levels may be evaluated, but are not approved limits until compatibility and adversarial tests establish that they preserve normal learner inputs and bound worst-case behavior.

## 4. Parser normalization and canonical form

Normalization must be deterministic and separate from semantic parsing.

Recommended order:
1. require input type string;
2. reject control characters and unsupported Unicode;
3. normalize only approved Unicode math aliases;
4. trim outer whitespace;
5. parse optional equation prefix with a strict left-side rule;
6. tokenize;
7. parse according to the versioned grammar;
8. validate AST node/operator/depth limits;
9. validate function names and argument counts;
10. produce canonical AST serialization;
11. derive canonical display expression separately.

Do not perform arbitrary regex replacement after AST parsing.

### 4.1 Equation prefix

The current cleaner discards anything before the first equals sign. That means it does not verify that the left side is y. The target parser should:
- accept a bare expression;
- optionally accept exactly y = expression;
- reject x = expression, unknown left sides, relational operators and multiple equals signs;
- retain the original user expression separately for audit;
- use only the parsed right-hand expression as the canonical function.

If broader equation forms are required later, add them as a new explicit grammar rule.

### 4.2 Canonical AST

Canonical AST should contain:
- node type;
- normalized operator/function;
- canonical numeric literal;
- ordered child nodes;
- grammar version.

Equivalent spellings such as 2x and 2*x may canonicalize to the same AST only if the parser explicitly defines them as equivalent.

The AST hash must not depend on whitespace or original Unicode operator spelling. The original input text may be stored separately for display/audit, subject to privacy and retention rules.

## 5. Domain analysis contract

A graph request is not safe to sample until the system can establish that the expression is defined over the requested domain.

For v1, define:

**DOMAIN_VALID_CONTINUOUS:** the expression is real-valued and continuous over the entire closed interval [xmin, xmax], and its output stays within the declared magnitude bound.

If the analyzer cannot prove this, it must not return DOMAIN_VALID_CONTINUOUS.

### 5.1 Interval analysis

Run a conservative interval evaluator over the AST before numerical sampling.

For an input interval X = [xmin, xmax]:
- Number/constant: singleton interval;
- x: X;
- unary plus/minus: interval transform;
- addition/subtraction: standard interval bounds;
- multiplication: min/max of four endpoint products;
- division: denominator interval must exclude zero;
- integer power: parity-aware interval operation; negative exponent requires base interval excludes zero;
- sin/cos: include endpoint and interior extrema; conservative [-1,1] is valid but may be too broad for tighter proofs;
- tan: argument interval must not contain any pi/2 + k*pi pole;
- sqrt: argument lower bound must be >=0;
- log: argument lower bound must be >0;
- exp: upper bound must remain within the output magnitude budget;
- abs: interval must be non-negative and bounded.

All interval arithmetic must be conservative. It may reject a mathematically safe expression when the interval approximation is too broad; it must not certify an unsafe expression.

### 5.2 Division and denominator roots

If a denominator interval contains zero:
1. attempt exact rational polynomial analysis only if the denominator AST is a supported polynomial with rational coefficients;
2. use a separately reviewed real-root isolation method to determine whether a root lies inside the requested interval;
3. if a root is present, return DOMAIN_DISCONTINUOUS;
4. if no root is present, recompute a tighter interval or continue only if the proof is complete;
5. if the denominator is non-polynomial or proof is inconclusive, return DOMAIN_UNVERIFIED.

Do not assume a finite sample grid proves a denominator never reaches zero.

### 5.3 Tangent poles

For tan(g(x)), analyze the range of g(x) over the requested interval. A pole exists when that range includes any pi/2 + k*pi value.

If the interval evaluator cannot bound g(x) tightly enough to prove no pole, return DOMAIN_UNVERIFIED.

Examples:
- tan(x) on [0,1]: continuous and potentially valid;
- tan(x) on [-5,5]: contains poles and must be rejected in strict v1;
- tan(2*x) on [0,1]: argument range includes a pole and must be rejected;
- tan(x^2) on [-1,1]: argument range [0,1], no pole; may be accepted if other bounds pass;
- tan(x^2) on [-5,5]: argument range includes poles; reject.

### 5.4 sqrt and log

- sqrt(g(x)) requires g(x) >=0 for the full interval.
- log(g(x)) requires g(x) >0 for the full interval.
- sqrt(x) on [-5,5] is not a full-domain v1 graph; return DOMAIN_PARTIAL or DOMAIN_INVALID.
- sqrt(x) on [0,5] is defined and continuous; may pass.
- log(x) on [-5,5] is invalid for the full interval.
- log(x) on [0.1,5] may pass.

Do not silently drop invalid sample points and connect the remaining curve.

### 5.5 Output magnitude and overflow

The current source rejects sampled y values whose absolute magnitude exceeds 1,000,000. Preserve this as a source-derived upper bound for initial v1 unless profiling and product requirements approve a change.

The domain analyzer should estimate a conservative output range before sampling. If the range cannot be bounded below the output limit, return OUTPUT_BOUND_UNVERIFIED or OUTPUT_OVERFLOW rather than starting unbounded computation.

## 6. Strict v1 versus segmented graph v2

### Option A — Strict continuous-domain v1 (recommended)

- The whole requested closed interval must be real-valued, defined and continuous.
- Any in-domain pole or unsupported domain boundary rejects the graph.
- No gap segmentation or line-bridging logic is needed.
- Text-only explanation may still be returned with an explicit graph-unavailable reason.

Advantages:
- smaller schema;
- easier independent verification;
- safer renderer;
- predictable sample arrays;
- fewer false visual claims.

Disadvantage:
- expressions such as tan(x) across a pole or sqrt(x) over a partly invalid interval cannot be plotted as partial curves.

### Option B — Segmented graph v2

- Domain analysis identifies disjoint valid intervals.
- The graph payload contains explicit curve_segments, each a start/end sample-index pair.
- The renderer draws separate SVG paths and never connects across gaps.
- Undefined intervals are labelled and not interpolated.
- Every segment boundary has an independent proof receipt.

This is more expressive but requires a reliable singularity/domain algorithm. It should not be included in v1 by default.

## 7. Safe execution after parsing

Recommended execution pipeline:
1. parse to the restricted AST;
2. validate the AST and domain;
3. produce a typed canonical expression;
4. evaluate samples using a bounded AST interpreter with NumPy operations;
5. construct SymPy expression objects directly from trusted AST nodes only when symbolic polynomial features are needed;
6. do not parse the original learner string with SymPy parse_expr;
7. do not generate executable Python from the original string;
8. validate finite sample output and independent oracle checks;
9. serialize only numeric graph data and safe display strings.

SymPy documentation warns parse_expr uses eval and lambdify uses exec; both should not receive unsanitized input. The target path should avoid string-to-code execution by using the restricted AST as the trust boundary.

References:
- https://docs.sympy.org/latest/modules/parsing.html
- https://docs.sympy.org/latest/modules/utilities/lambdify.html

If a future implementation still uses lambdify, it must only receive a SymPy expression constructed from the already validated AST, never raw learner text. This would still require a separate security review because lambdify generates code internally.

## 8. Error and readiness states

Use explicit result states:

| State | Meaning | Graph render allowed? |
|---|---|---:|
| INPUT_INVALID | wrong type, syntax or unsupported identifier | no |
| INPUT_LIMIT_EXCEEDED | length, token, depth, node or operator budget exceeded | no |
| DOMAIN_PARTIAL | function undefined on part of requested interval | no in v1 |
| DOMAIN_DISCONTINUOUS | pole or discontinuity inside interval | no in v1 |
| DOMAIN_UNVERIFIED | analyzer cannot prove safe full-domain behavior | no |
| OUTPUT_OVERFLOW | estimated or sampled y exceeds declared bound | no |
| DEPENDENCY_UNAVAILABLE | required numerical runtime absent | no |
| COMPUTATION_FAILED | numerical evaluation failed | no |
| ORACLE_MISMATCH | independent sample/root/feature verification failed | no |
| GRAPH_READY | parser, domain, execution, output and oracle gates pass | yes |
| TEXT_ONLY | explanation available but no graph is supplied | no graph type |

Do not collapse these into None or a generic failed boolean. The API can return a safe text-only explanation, but the lesson must not contain draw.type=graph unless GRAPH_READY.

## 9. Required domain/parser test matrix

| ID | Expression/domain | Expected v1 result |
|---|---|---|
| DOM435-01 | 2*x+1, [-5,5] | valid continuous |
| DOM435-02 | 2x, [-5,5] | valid if implicit multiplication is retained |
| DOM435-03 | y = x^2, [-5,5] | valid equation-prefix form |
| DOM435-04 | z = x^2, [-5,5] | reject invalid left-hand side |
| DOM435-05 | x = 1, [-5,5] | reject; not a function graph |
| DOM435-06 | tan(x), [0,1] | valid continuous |
| DOM435-07 | tan(x), [-5,5] | discontinuous; reject |
| DOM435-08 | tan(2*x), [0,1] | discontinuous; reject |
| DOM435-09 | 1/(x-0.1), [-5,5] | denominator root in domain; reject |
| DOM435-10 | 1/(x^2+1), [-5,5] | valid if exact denominator analysis proves non-zero |
| DOM435-11 | 1/x, [-5,5] | denominator root at zero; reject |
| DOM435-12 | sqrt(x), [0,5] | valid continuous |
| DOM435-13 | sqrt(x), [-5,5] | partial domain; reject v1 |
| DOM435-14 | log(x), [0.1,5] | valid continuous |
| DOM435-15 | log(x), [-5,5] | invalid full domain; reject |
| DOM435-16 | exp(x), [-5,5] | valid if output bound passes |
| DOM435-17 | exp(x), [0,20] | output bound exceeded; reject |
| DOM435-18 | tan(x^2), [-1,1] | valid if interval proof confirms no pole |
| DOM435-19 | tan(x^2), [-5,5] | pole in argument range; reject |
| DOM435-20 | nested parentheses beyond limit | INPUT_LIMIT_EXCEEDED |
| DOM435-21 | unknown function | INPUT_INVALID |
| DOM435-22 | arbitrary attribute/call syntax | INPUT_INVALID |
| DOM435-23 | 1e-3 | reject ambiguous scientific notation |
| DOM435-24 | x**9 | accepted if numeric/domain/output checks pass |
| DOM435-25 | x**10 | reject current one-digit exponent rule |
| DOM435-26 | multiple equals signs | reject |
| DOM435-27 | expression length 80 | parser boundary test |
| DOM435-28 | expression length 81 | reject |

These cases must run against the actual parser and graph pipeline. They are not existing passing tests.

## 10. Independent domain-proof matrix

| Expression feature | Proof approach | Failure behavior |
|---|---|---|
| Polynomial denominator | exact rational coefficients + real-root isolation | reject if root in interval |
| Non-polynomial denominator | conservative interval excludes zero | DOMAIN_UNVERIFIED if inconclusive |
| tan argument | interval range excludes all pi/2+k*pi | reject/unverified otherwise |
| sqrt argument | interval lower bound >=0 | reject/unverified otherwise |
| log argument | interval lower bound >0 | reject/unverified otherwise |
| exp output | interval upper bound within 1,000,000 | OUTPUT_OVERFLOW/unverified |
| negative integer power | base interval excludes zero | reject/unverified otherwise |
| general arithmetic | conservative interval propagation | reject/unverified if non-finite/too broad |

The domain analyzer must be conservative: false rejection is acceptable for v1; false certification is not.

## 11. Compatibility and migration

Before replacing the SymPy string cleaner:
- collect real graph expressions from current tests, documentation and approved examples;
- classify each by the current cleaner and parser result;
- preserve supported implicit multiplication and Unicode operator behavior unless intentionally changed;
- reject arbitrary equation left-hand sides that were previously silently discarded;
- preserve the signed one-digit exponent limit unless a new grammar version approves otherwise;
- compare canonical AST output with existing SymPy parse results for the compatibility corpus;
- record every intentional compatibility break and its learner-facing message.

No existing lesson row should be rewritten as a result of this parser change. Legacy graph expressions remain display text only unless regenerated and verified.

## 12. Priority findings

| ID | Severity | Finding |
|---|---|---|
| DOMAIN435-01 | CRITICAL | Finite sample evaluation does not prove continuity; tan/rational poles between points can be bridged by a single curve. |
| DOMAIN435-02 | HIGH | Current equals handling discards any left-hand side without validating that it is y. |
| DOMAIN435-03 | HIGH | Current input language delegates implicit multiplication/function semantics to SymPy transformations instead of a versioned grammar. |
| DOMAIN435-04 | HIGH | Domain failures for division, sqrt/log and tan are not represented with precise states. |
| DOMAIN435-05 | HIGH | SymPy parse_expr/lambdify execute generated code internally; the restricted AST should become the primary trust boundary. |
| DOMAIN435-06 | MEDIUM | Current signed one-digit exponent restriction is not documented as a versioned grammar rule. |
| DOMAIN435-07 | MEDIUM | Current broad exception-to-None behavior loses the distinction between syntax, domain, dependency, overflow and computation errors. |
| DOMAIN435-08 | MEDIUM | A conservative domain analyzer may reject some valid expressions; this is preferable to falsely claiming a continuous graph in v1. |

## 13. Recommended decisions

1. Approve a bounded Pratt/precedence parser with explicit AST node types.
2. Preserve current expression length, numeric digit and signed one-digit exponent limits in v1 until compatibility review.
3. Restrict optional equation prefix to y=expression; reject arbitrary left-hand sides and multiple equals signs.
4. Use a conservative interval/domain analyzer before sampling.
5. Require full real-valued continuity over the requested closed interval for v1.
6. Reject tan poles, denominator roots and partial sqrt/log domains rather than drawing through them.
7. Avoid parse_expr and lambdify on raw learner text; construct/evaluate only from the validated AST.
8. Return specific domain/input/resource errors and never fall back to graph success.

## 14. Acceptance gates

- [ ] Parser grammar and precedence are explicit and versioned.
- [ ] Current accepted implicit-multiplication forms are inventoried and regression-tested.
- [ ] Non-string input and unsupported Unicode are rejected.
- [ ] Equation left-hand side is validated.
- [ ] Exponent limit is accurately documented as signed one digit in v1.
- [ ] AST/token/depth/operator limits are measured and enforced.
- [ ] Domain analysis proves full-interval real-valued continuity before v1 sampling.
- [ ] Division/tan poles and sqrt/log domain boundaries are rejected or explicitly represented.
- [ ] No graph is emitted when domain status is partial, discontinuous or unverified.
- [ ] Raw learner text is never passed to parse_expr/lambdify.
- [ ] Error states distinguish syntax, domain, dependency, overflow, resource and oracle failures.
- [ ] No parser, source, tests, dependencies, frontend, CI, worker, migration or deployment changed.

## 15. Status and next batch

The safe graph grammar and strict continuous-domain policy are specified, but parser compatibility, interval arithmetic soundness and performance remain unverified. Segmented discontinuous graphs are deferred to a later schema version.

**Next Batch 436 — D-01 Graph Interval Arithmetic Soundness, Domain Proof Cases and Discontinuity False-Negative Audit.**

- Formalize interval operations for every AST node, including negative powers and trig poles.
- Construct adversarial cases where coarse interval bounds over-approximate or under-approximate the true range.
- Define exact polynomial denominator root proof and conservative fallback behavior.
- Prove no singularity can be silently missed by sample-grid coincidence.
- Documentation-only; no parser, code, tests, dependencies, frontend, CI, worker or deployment changes.
