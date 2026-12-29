# D-01 Graph Schema Field-Level Limits, JSONB Size Budget and Deterministic Serialization — Batch 433

**Document ID:** MINDLOOM-ARCH-438  
**Research batch:** 433  
**Status:** IN_RESEARCH / DRAFT — source-derived schema and serialization specification; no code or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 430–437  
**Decision:** GraphLesson v1 numeric limits and canonical digest policy remain PENDING owner approval

---

## 1. Executive result

The current graph implementation has useful implicit bounds, but they are spread across the expression cleaner, NumPy sampler, graph lesson generator, AI lesson normalizer, output validator and Supabase migration. The current output validator does not enforce most of those bounds.

Source-derived baseline facts:
- graph expression length is capped at 80 characters;
- numeric tokens are capped at six digits, and the exponent syntax is separately restricted to a signed one-digit integer (including a parenthesized form);
- x-axis range wider than 200 is silently reset to [-5, 5];
- graph sampling defaults to 240 points, but the function accepts an n argument without validating it;
- sampled y values must be finite and have absolute magnitude no greater than 1,000,000;
- x/y samples are rounded to four decimal places;
- root detection covers polynomial degree 1–4; a quadratic can add one vertex; an intercept is added when zero lies in the x-domain;
- the lesson table contains at most six sample points;
- the graph lesson has at most 11 steps under the current algorithm;
- each graph step repeats the full 240-element x and y arrays;
- the database rejects lesson_content larger than 262,144 bytes;
- graph output validation currently accepts numeric strings and booleans through float conversion, permits a graph object without arrays, and has no graph-specific array length cap.

The target contract must make these limits explicit, reject invalid types, distinguish input rejection from silent fallback, and use deterministic serialization for graph and lesson hashes.

No measured worst-case payload size, CPU time or memory profile is available in this source audit. No new limit is claimed to be empirically optimal.

## 2. Source baseline and evidence

| Path | Blob SHA | Source fact |
|---|---|---|
| src/engines/graph_spec.py | 7c322402c12a6594478deed1413ca51a67626f49 | Expression cleaning, axis handling, 240-point default, y bound, four-decimal sample rounding |
| src/engines/graph_lesson.py | 0c1d71ee0215b7ec10c6439358c74de4de6a14a8 | Table selection, graph state, duplicated base arrays and staged lesson construction |
| src/engines/output_validator.py | 8801dbb55406bb51b5f92f52933346db778960a6 | Graph step checks and current type/bounds gaps |
| src/ai_engine.py | 70a6e7adb727831abadb1bfc74843815a259e15f | AI lesson axis normalization and graph step cap |
| src/engines/capability_catalog.py | fec7fbb5365bc224d9609f020cc9f830e32f90c7 | Existing sorted-key compact JSON + SHA-256 manifest hash convention |
| tests/test_capability_catalog.py | a07f3fa8d8b443fbe7f1dba06ac7f6bad2036086 | Repeated declaration hash stability test |
| tests/test_lesson_graph_normalization_safety.py | ec259c60cec9eca83d146ad358d742d26296c3f8 | Axis NaN/Infinity/overflow normalization tests only |
| supabase/migrations/20261216043500_mindloom_persist_lesson_content.sql | dba42dc535c5634fda7f8316b573882dfc491f65 | JSONB object and 262,144-byte pg_column_size constraint |

## 3. Source-derived current field limits

### 3.1 Expression input

The current cleaner:
- coerces the supplied value to text;
- normalizes caret to exponentiation and several Unicode math operators;
- if an equals sign is present, discards everything through the first equals sign;
- strips whitespace;
- rejects empty strings and strings longer than 80 characters;
- allows only ASCII letters, digits, plus, minus, multiply, divide, exponent, parentheses, dot and whitespace;
- rejects identifiers not in x, sin, cos, tan, sqrt, exp, log, abs, pi and e;
- rejects numeric tokens longer than six digits;
- rejects chained exponent syntax and limits each exponent literal to -9 through 9;
- checks that exponent syntax begins with a one-digit integer or a parenthesized one-digit integer.

Important omissions:
- non-string inputs are coerced rather than rejected at the graph boundary;
- there is no explicit maximum absolute exponent value;
- there is no explicit AST node count;
- there is no explicit nesting/parenthesis depth limit;
- there is no explicit operation count;
- the maximum six-digit token permits a maximum exponent magnitude of 9, but no explicit AST depth or operation-count budget;
- a wide x-domain is silently reset instead of returning an explicit invalid-bounds result.

Target GraphLesson v1 must validate the input type before normalization. A request value must be a string, not a list/object converted to a string.

### 3.2 Sampling and numerical range

Current build_graph behavior:
- signature default: n=240;
- converts xmin/xmax to float;
- if xmin is not less than xmax, or xmax-xmin exceeds 200, replaces both with -5 and 5;
- samples with NumPy linspace;
- evaluates with a NumPy-backed SymPy lambdify function;
- rejects non-finite y samples;
- rejects if maximum absolute y exceeds 1,000,000;
- calculates y-axis limits including zero;
- if y-axis span is less than 1e-6, expands the y range by one unit on both sides;
- rounds xs and ys to four decimal places in the returned payload.

The function does not validate n. The current graph lesson caller uses the default, but an explicit contract must not rely on every future caller remembering that default.

### 3.3 Feature point bounds

The current code can add:
- up to four real roots for polynomial degree 1–4 that lie within the x-domain;
- one quadratic vertex;
- one y-intercept if x=0 is within the domain.

Thus the current source-derived upper bound is six feature records before any deduplication across different feature kinds. Root points are deduplicated by x rounded to three decimal places; vertex and intercept are separate feature types.

The schema should use stable feature IDs and a type enum rather than relying on array position alone.

### 3.4 Teaching table and step bounds

The graph lesson table:
- starts with integer x values inside the x-domain;
- if more than six exist, selects the six closest to zero;
- if fewer than two exist, creates four evenly spaced x values and rounds them to one decimal place;
- skips any table y value that is non-finite;
- returns None if fewer than two valid table points remain.

The lesson stages are:
1. initial axes;
2. one step per table point (maximum six);
3. curve drawing;
4. optional roots;
5. optional quadratic vertex;
6. final explore step.

Maximum current step count: 11. Minimum successful step count under the current logic: 5 (initial axes + two table points + curve + explore). This is a source-derived count, not a general promise for future graph algorithms.

### 3.5 Current output validator gaps

The current graph step validator:
- permits a missing graph object;
- permits a graph dictionary without x/y arrays;
- checks equal array lengths only when one of the arrays is present;
- calls float(value) before math.isfinite;
- therefore accepts booleans and numeric strings as numeric samples;
- does not enforce the expected sample count;
- does not enforce increasing x samples;
- does not compare sample domain with axis bounds;
- does not ensure y-axis bounds enclose all samples;
- does not cap feature/marker/state arrays;
- does not impose a graph-specific serialized byte limit.

Graph-engine validation must require the complete GraphLesson v1 structure, not just a list of speech/text steps.

## 4. Proposed GraphLesson v1 field contract

These are proposed maximums/requirements for the first schema version. Source-derived values are marked as such; any changed limit requires a schema version bump and benchmark evidence.

| Field | Type | Proposed rule | Basis |
|---|---|---|---|
| schema_version | string | exact value mindloom.graph.v1 | new contract |
| id | string | stable content-derived identifier; bounded length 80 | new contract |
| kind | string | exact value cartesian_single_variable | current engine scope |
| expression.canonical | string | non-empty, <=80 characters | source cleaner |
| expression.display | string | <=160 characters | display contract, measure before final |
| expression.variable | string | exact x | source grammar |
| axes.x_min/x_max | finite number | x_min < x_max; span <=200; reject rather than silently reset | source range |
| axes.y_min/y_max | finite number | finite; y_min < y_max; must enclose all y samples | source range |
| samples.xs | array[number] | exactly 240 values in v1 | current builder default |
| samples.ys | array[number] | exactly 240 values in v1 | current builder default |
| samples values | number | finite JSON numbers; booleans/strings rejected | strict typing |
| samples.y | number | abs(value) <=1,000,000 | source computation bound |
| samples.x | number | strictly increasing and within x bounds | linspace contract |
| features | array/object | at most six feature records | source-derived max |
| feature kind | enum | root, vertex, intercept | source code |
| states | array[object] | 5–11 in v1 | current lesson generator |
| state.plotted_count | integer | 0–6 | table maximum |
| state.new_sample_index | integer or null | 0–5 and less than plotted_count/available samples as defined by reveal semantics | table maximum |
| state.curve_state | enum | none, draw, full | source code |
| state feature refs | array[string] | every ID resolves to a feature | referential integrity |
| state.explore | boolean | true only when the active renderer supports interaction | current explore step |
| state.hold | boolean | optional explicit pause | source code |
| graph asset | object | one copy of xs/ys; no repeated per-step arrays | canonicalization |
| total graph payload | UTF-8 JSON bytes | bounded by an approved measured application budget | pending measurement |

The exact maximum for display text and total graph asset bytes remains provisional until the full canonical schema is measured with Bengali and English narration, labels, feature metadata and all supported states.

## 5. Numeric representation and precision

### 5.1 Existing precision behavior

The current graph builder rounds:
- xs to four decimal places;
- ys to four decimal places;
- root x values to four decimal places;
- vertex x/y values to four decimal places;
- intercept y to four decimal places.

Axis limits are returned as floats without the same explicit rounding. Feature labels are formatted to two decimal places.

This creates several representations of the same quantity:
- computed SymPy/NumPy value;
- rounded sample coordinate;
- rounded feature coordinate;
- display label with two decimals.

These representations must not be silently treated as identical.

### 5.2 Proposed numeric policy

For GraphLesson v1:
1. preserve the current four-decimal sample/feature behavior for compatibility until a separate accuracy review approves a change;
2. define whether axis bounds are serialized as full finite binary64 values or normalized to a fixed decimal precision;
3. never derive numeric values back from display labels;
4. use the numeric sample arrays as the source for the SVG curve;
5. make labels a display-only representation;
6. include numeric policy version in the graph contract hash;
7. compare the pre-rounded computation against an independent oracle, then separately verify the rounded serialized output against the declared tolerance.

A future precision change requires a schema/algorithm version change and a before/after comparison on representative functions, especially near zero, large y values, steep curves and roots close to one another.

### 5.3 Strict JSON number rules

- Reject NaN, positive Infinity and negative Infinity before serialization.
- Reject booleans even though Python treats bool as a subclass of int.
- Reject numeric strings; do not silently convert them in the output validator.
- Reject decimal strings, complex values and arbitrary numeric objects in the JSON graph payload.
- Validate all nested numeric fields, not only xs/ys.
- Do not permit a graph object with absent arrays to pass GraphLesson v1 validation.

## 6. Bounds and normalization semantics

The current code silently replaces invalid/reversed/wide x bounds with [-5,5]. AIEngine._normalize separately normalizes invalid/non-finite bounds to defaults.

Two independent normalization points can disagree and hide the learner's requested domain.

Target contract:
- API/input validation decides whether requested bounds are valid;
- graph computation receives already validated bounds;
- graph computation returns the exact accepted bounds in the result;
- no downstream layer silently changes them;
- if a product-level default is chosen, it must be explicit in the route/plan and disclosed as a default;
- invalid bounds return a structured error such as invalid_graph_bounds;
- out-of-range bounds return a structured error such as graph_domain_too_wide;
- if an automatic clamp is ever approved, return requested_bounds, effective_bounds and adjustment_reason so the UI can explain it.

Do not silently replace a learner's requested domain with [-5,5].

## 7. Expression complexity and resource controls

The current 80-character limit is not a complete complexity budget. The six-digit numeric-token limit does not prevent a very large exponent. Parenthesis depth and AST size are not separately bounded.

Required future controls:
- fixed v1 sample count of 240; n must not be user-controlled;
- explicit AST node limit;
- explicit maximum nesting depth;
- explicit token and operator count;
- explicit maximum exponent magnitude;
- explicit maximum number of function calls;
- explicit wall-clock deadline;
- explicit CPU/memory budget or an isolated worker boundary;
- deterministic cancellation/failure status;
- no fallback that accepts an expression when the validator cannot load.

Exact AST/depth/exponent limits must be selected by adversarial test and performance measurement. Do not copy the safe arithmetic executor's exponent limit without checking graph use cases and mathematical correctness.

## 8. Canonical JSON and digest design

### 8.1 Existing project convention

Capability catalog currently computes its manifest hash using:
- json.dumps with sort_keys=True and compact separators;
- UTF-8 encoding;
- SHA-256.

A test asserts repeated catalog generation produces the same hash.

This is a useful Python-local convention, but it is not automatically a cross-language canonical JSON specification.

### 8.2 Strict serialization

Python 3.12 json.dumps defaults allow_nan=True and sort_keys=False. The default encoder can emit NaN/Infinity tokens, which are not valid JSON numbers. The graph pipeline must explicitly reject non-finite values and serialize with allow_nan=False.

For a Python-only deterministic receipt, the project may reuse the existing sorted-key/compact-separator convention after:
- rejecting non-string object keys;
- rejecting non-finite numbers;
- normalizing numeric types;
- defining Unicode and escaping behavior;
- versioning the serialization profile.

### 8.3 Cross-language canonicalization

If the browser or another service must independently verify a digest, use a documented cross-language scheme such as RFC 8785 JSON Canonicalization Scheme (JCS), rather than assuming Python sorted-key JSON is equivalent.

RFC 8785 specifies deterministic property sorting and ECMAScript-compatible primitive serialization for hashable JSON. Python's default encoder has different defaults and behavior for non-finite values. A vetted JCS implementation should be evaluated before introducing a new dependency or writing custom canonicalization code.

References:
- RFC 8785: https://www.rfc-editor.org/rfc/rfc8785.html
- Python 3.12 json module: https://docs.python.org/3.12/library/json.html

Do not claim a digest is JCS-compatible unless the actual canonicalization implementation passes RFC 8785 test vectors.

### 8.4 Hash boundaries

Use separate hashes for distinct evidence:

| Digest | Covers | Excludes |
|---|---|---|
| graph_input_hash | canonical expression, requested/effective bounds, graph contract version | AI narration, timestamps |
| graph_output_hash | canonical graph geometry, features, states and numeric policy | unrelated lesson text |
| graph_contract_hash | schema version, grammar version, numeric policy and declared limits | runtime execution output |
| lesson_hash | full canonical Lesson v2 including graph references, narration and writing sequence | provider secrets and volatile request diagnostics |
| execution_receipt_hash | input/output hashes, engine build, Python/dependency versions, verifier result | raw secrets and tokens |

The graph content hash must not be reused as a lesson ID when narration or learning level changes. The lesson hash must change if the graph reference or narration changes.

### 8.5 Stable identifiers

Recommended:
- graph_id derived from graph contract version plus graph_output_hash;
- state_id derived from graph_id plus ordered state index and canonical state content;
- lesson step id derived from lesson identity plus ordered step identity, or deterministically assigned during lesson assembly;
- no random IDs in the canonical graph payload;
- if random session IDs are used, keep them outside graph content hashes.

Hash inputs must be length-bounded and canonicalized before hashing. A hash does not prove mathematical correctness; it only identifies the exact data/contract bytes.

## 9. JSONB persistence size budget

The current migration enforces:
- lesson_content must be a JSON object;
- pg_column_size(lesson_content) must be <=262,144 bytes.

The current graph engine repeats 240 x values and 240 y values in each graph step. With up to 11 steps, this multiplies the same geometry in the graph output. Canonical graph asset storage removes that repeated array cost.

Required size protocol:
1. build real graph output from the current engine;
2. assemble the proposed canonical GraphLesson v1;
3. add maximum supported number of states and feature records;
4. add representative Bengali and English narration/writing sequences;
5. serialize with the approved strict canonical profile;
6. measure UTF-8 bytes and, in disposable PostgreSQL using the actual column/check, pg_column_size;
7. measure the full API response separately from the persisted lesson object;
8. record p50/p95/max observed sizes over the deterministic corpus;
9. set an application budget with measured headroom below 262,144 bytes;
10. fail before persistence if the lesson exceeds the application budget.

Do not assume compressed JSONB size equals UTF-8 response size. Do not rely on database rejection as the normal size-control mechanism.

The engine_execution response currently contains full execution details, but the database stores only lesson_content. Once the graph asset is merged into Lesson v2, avoid returning a second full copy of graph arrays in engine_execution.

## 10. Deterministic serialization acceptance vectors

The future serializer tests should cover:
- property insertion order permutations produce identical canonical bytes;
- repeated graph generation with identical input and pinned dependencies produces identical graph output hash;
- Bengali strings and combining characters serialize deterministically;
- negative zero normalization policy is explicit;
- NaN and Infinity are rejected;
- booleans are rejected in numeric graph fields;
- integer and floating representations follow the declared numeric policy;
- arrays retain semantic order and are never sorted;
- state IDs remain stable when narration changes but graph geometry does not;
- graph output hash changes when sample values, axes, features or state data change;
- lesson hash changes when narration, sequence or graph references change;
- schema/algorithm version change changes contract hash;
- database JSONB reload canonicalizes to the same digest;
- duplicate keys are rejected at parse boundary if raw JSON text is accepted;
- UTF-8 byte count and JSONB storage size are both recorded.

Do not sort arrays: sample order, feature order and lesson-step order are semantic.

## 11. Field-level adversarial cases

| ID | Input/output mutation | Expected result |
|---|---|---|
| LIM433-01 | expression is a list/object | reject wrong input type; do not stringify |
| LIM433-02 | expression length 81 | reject over length |
| LIM433-03 | unknown function or symbol | reject before SymPy parser |
| LIM433-04 | 7-digit numeric token | reject |
| LIM433-05 | huge exponent within six-digit token allowance | reject by explicit exponent budget |
| LIM433-06 | deeply nested parentheses within 80 characters | reject by depth/node budget |
| LIM433-07 | n=241 or n=1,000,000 passed to build layer | reject; v1 sample count remains fixed at 240 |
| LIM433-08 | reversed x bounds | reject, do not silently reset |
| LIM433-09 | x range >200 | reject or explicit product-approved adjustment receipt |
| LIM433-10 | x/y array length mismatch | reject |
| LIM433-11 | x/y array contains NaN or Infinity | reject |
| LIM433-12 | x/y array contains true or "1.0" | reject strict numeric type |
| LIM433-13 | xs not strictly increasing | reject |
| LIM433-14 | sample x outside declared x bounds | reject |
| LIM433-15 | y sample outside declared output bound | reject |
| LIM433-16 | graph object missing samples | reject GraphLesson v1 |
| LIM433-17 | 241 sample values | reject |
| LIM433-18 | 12 graph states | reject v1 unless schema version changes |
| LIM433-19 | dangling feature/state reference | reject |
| LIM433-20 | lesson_content above 262,144 bytes | fail before persistence with explicit size error |

These are future contract tests, not existing passing tests. The source audit did not execute them.

## 12. Compatibility and migration

- Existing persisted lessons without schema_version are treated as legacy Lesson v1.
- Legacy text/math steps continue to render through the existing path.
- Legacy graph steps containing only expression/content are not upgraded to verified GraphLesson v1 automatically.
- Only new graph lessons produced by the validated graph pipeline receive GraphLesson v1 visual assets.
- Session reload must preserve the exact graph schema and state references.
- A future migration may add an index or separate table only if JSONB storage/queries require it; no relational schema change is justified by this batch alone.
- Schema changes must not require rewriting every historical lesson row.

## 13. Priority findings

| ID | Severity | Finding |
|---|---|---|
| SIZE433-01 | HIGH | Current graph sample count is a default, not a validated fixed maximum; build_graph accepts an unbounded n parameter. |
| SIZE433-02 | HIGH | Current graph validator accepts booleans/numeric strings and allows graph data to be absent. |
| SIZE433-03 | HIGH | Axis fallback silently changes requested bounds to [-5,5]. |
| SIZE433-04 | HIGH | Six-digit numeric-token rule does not define a safe exponent magnitude, AST depth or operation budget. |
| SIZE433-05 | MEDIUM | 240-point arrays are repeated across each of up to 11 graph steps. |
| SIZE433-06 | MEDIUM | Existing four-decimal sample rounding and two-decimal labels need an explicit accuracy/tolerance contract. |
| SIZE433-07 | MEDIUM | Python manifest hash convention is deterministic for its current payload but is not a declared cross-language JCS profile. |
| SIZE433-08 | MEDIUM | Current JSON serialization call sites do not consistently set allow_nan=False or sort_keys. |
| SIZE433-09 | MEDIUM | JSONB size ceiling exists, but no measured canonical graph lesson size budget or preflight is documented. |

## 14. Acceptance gates

- [ ] GraphLesson v1 field types and source-derived limits are approved.
- [ ] n is fixed/bounded and cannot be set to arbitrary caller input.
- [ ] expression type, length, tokens, exponent, depth and operation limits are explicit.
- [ ] invalid axis bounds are rejected or explicitly adjusted with a receipt.
- [ ] numeric output rejects bool, strings, NaN and Infinity.
- [ ] exactly 240 samples and 5–11 states are enforced for GraphLesson v1.
- [ ] graph feature/state references are validated.
- [ ] numeric precision and oracle tolerances are versioned.
- [ ] canonical serialization profile is chosen; RFC 8785 compliance is tested if cross-language hashing is required.
- [ ] graph/input/output/lesson/contract digests have distinct boundaries.
- [ ] actual canonical lesson sizes are measured against the 262,144-byte JSONB constraint.
- [ ] application size budget has measured headroom and rejects oversized lessons before persistence.
- [ ] existing lesson-v1 records remain readable without being mislabelled as verified graph assets.
- [ ] no source, tests, schema migrations, dependencies, frontend, CI, worker or deployment changed.

## 15. Status and next batch

GraphLesson v1 has a source-derived baseline for expression length, sample count, numeric magnitude, rounding, feature count and state count. Strict field validation, explicit exponent/depth budgets, deterministic serialization and database size measurements remain to be approved and implemented.

**Next Batch 434 — D-01 Graph Correctness Oracle, Property-Based Boundary Matrix and Numerical Tolerance Protocol.**

- Define independent expected-value oracles for graph samples, roots, vertices and intercepts.
- Cover singularities, discontinuities, near-zero values, high powers, trigonometric functions and axis edge cases.
- Establish numerical tolerances that account for four-decimal output rounding.
- Separate mathematical correctness evidence from schema/serialization correctness.
- Documentation-only; no code, tests, dependencies, migrations, frontend, CI or deployment changes.
