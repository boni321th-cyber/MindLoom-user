# D-01 G1 Stage-A Test Fixture Mutation Isolation and Property-Boundary Review — Batch 478

**Document ID:** MINDLOOM-ARCH-483  
**Research batch:** 478  
**Status:** IN_RESEARCH / DRAFT — deterministic mutation/property test design; no fixture or test created/executed  
**Application baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 474, 476 and 482  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

The NRM fixture is small enough that deterministic finite mutation matrices are more valuable than introducing a property-testing dependency. G1-A should use standard-library unittest subTests with stable labels and independent expected outcomes.

The core invariants are:
- any authorization value other than literal `True` denies graph output;
- a non-string expression never reaches the cleaner;
- a missing/non-callable/raising/invalid-result cleaner denies graph output;
- graph count never exceeds two accepted graphs;
- non-graph draws and valid sequence content/order remain unchanged;
- each test mutation is isolated from the base fixture and other test methods.

No Hypothesis dependency, random fuzzing, fixture file or source/test change is needed.

## 2. Fixture ownership and mutation isolation

### 2.1 Ownership

- `G1-A-NRM-MIN-01` is a read-only base fixture definition.
- Every test method obtains a fresh deep copy.
- No test mutates a shared module-level nested dict/list in place.
- Child-process test receives a serialized copy and does not mutate the parent fixture.
- Expected output literals are separate from input objects.
- Cleaner stubs are local to each test and record calls only in that test's scope.

### 2.2 Isolation assertions

| ID | Mutation | Required assertion |
|---|---|---|
| ISO-01 | Change copied graph expression | base fixture expression remains `x**2` |
| ISO-02 | Change copied sequence.write | base fixture sequence remains unchanged |
| ISO-03 | Change copied nested draw.content | base fixture draw content remains unchanged |
| ISO-04 | Mutate a validator stub's call ledger | another test's ledger remains empty |
| ISO-05 | Run a failing assertion after fixture mutation | later test receives a clean base copy |
| ISO-06 | Serialize child fixture and mutate child object | parent fixture digest/object remains unchanged |
| ISO-07 | Reuse one fixture across multiple subTests | each subTest receives an independent copy |
| ISO-08 | Reorder a copied step list | base fixture step order remains unchanged |

The production normalizer is not required to deep-copy the entire lesson. These tests protect test data isolation, not a new runtime immutability contract.

### 2.3 Fixture integrity

Before and after a test that mutates a copy:
- compare the base fixture with a deep-copied snapshot;
- optionally recompute the named fixture digest;
- assert the base object and digest are unchanged.

Do not compute expected normalized output from the base fixture after it has been mutated.

## 3. Deterministic finite property matrix

### 3.1 Authorization property

Property:
`allow_graph_draw is not True ⇒ graph output is impossible`.

Test values:
- omitted;
- `None`;
- `False`;
- `0`;
- `1`;
- `"true"`;
- empty/non-empty list;
- empty/non-empty dict;
- arbitrary object.

For each:
- validator stub returns a valid non-empty string if called;
- expected graph draw is exact text fallback;
- validator call count is zero.

The literal `True` positive branch is tested separately.

### 3.2 Expression-type property

Property:
`expression is not str ⇒ graph output is impossible and cleaner is not called`.

Values:
- `None`;
- `False`;
- integer;
- float;
- list;
- dict;
- arbitrary object.

For each:
- authorization is literal true;
- cleaner spy is callable;
- expected fallback is exact;
- cleaner call count is zero.

String subclasses follow the documented `isinstance(value, str)` rule; no additional coercion is permitted.

### 3.3 Validator-result property

Property:
`cleaner result is not a non-empty string after strip ⇒ graph output is impossible`.

Results:
- `None`;
- `False`;
- `""`;
- whitespace-only string;
- integer;
- float;
- list;
- dict;
- arbitrary object.

For each:
- authorization true;
- expression is a valid string;
- cleaner is called exactly once;
- graph is downgraded to text.

A non-empty string is the only result class that passes this predicate.

### 3.4 Validator-exception property

Property:
`ordinary Exception from cleaner ⇒ text fallback and no exception escapes`.

Use deterministic controlled exceptions such as:
- ValueError;
- RuntimeError;
- one custom Exception subclass.

Assert:
- exception does not escape;
- cleaner is called once;
- graph keys are removed;
- remaining lesson steps are normalized normally.

Do not catch or convert `BaseException` process-control signals. Do not deliberately raise KeyboardInterrupt/SystemExit in the normalizer unit suite.

## 4. Graph-count boundary properties

The existing maximum is two accepted graph draws.

| Case | Input | Expected accepted graph count |
|---|---|---:|
| GC-01 | one valid authorized graph | 1 |
| GC-02 | two valid authorized graphs | 2 |
| GC-03 | three valid authorized graphs | 2; third text |
| GC-04 | first graph invalid, second valid | 1 |
| GC-05 | first valid, second invalid, third valid | 2 |
| GC-06 | authorization false for all three | 0 |
| GC-07 | graph limit already reached, cleaner would raise | no third cleaner call; text fallback |

A graph-count test must use independent literal expected draw types and validator call counts.

### 4.1 Sequence interaction boundary

The existing source increments the graph counter before sequence validation. This means a graph that passes cleaner validation but later fails its sequence can consume a graph slot. Document 479 records this as an existing out-of-scope ordering nuance.

G1-A must:
- avoid changing this ordering;
- avoid claiming the counter counts only surviving graph steps;
- not silently fix it while refactoring the normalizer;
- retain a separate issue for future review if the product requires a different rule.

## 5. Non-graph and sequence invariants

### 5.1 Draw preservation

For math and text draws:
- draw type is preserved according to current normalization rules;
- content is preserved after existing tidy normalization;
- graph authorization flag does not alter the draw;
- sequence order and values are preserved.

### 5.2 Sequence preservation

- one through four sequence units remain accepted;
- zero or more than four units causes the step to be discarded;
- missing/empty write, pronounce or explain remains invalid;
- existing maximum field lengths remain unchanged;
- spoken fields containing raw mathematical notation remain invalid;
- concatenated write content must equal normalized draw content;
- minimum three surviving steps remains unchanged;
- maximum fourteen-step truncation behavior remains unchanged.

G1-A should not introduce a new sequence algorithm or prompt contract.

## 6. Mutation precedence and independent expected values

If a test applies multiple potential defects, isolate them into separate subTests. Do not combine invalid authorization, invalid expression and raising validator in one input and then assert only a text fallback; that would not prove which gate prevented cleaner execution.

Recommended order:
1. one valid baseline fixture;
2. one mutated dimension;
3. one controlled cleaner behavior;
4. one exact expected object;
5. one call-count assertion;
6. one fixture immutability assertion.

Expected values must be literal. Do not reuse the same helper to generate both production input and expected output.

## 7. Property testing tool choice

Use standard-library unittest subTests and a bounded deterministic case matrix.

Do not add:
- Hypothesis;
- Faker;
- random seeds;
- fuzzing dependencies;
- generated graph data;
- external oracle services.

Reasons:
- authorization/validator domains are finite and explicitly enumerated;
- deterministic cases are easier to audit and map to NRM IDs;
- the G1-A scope forbids dependency changes;
- random fuzzing would not replace the exact negative controls.

A future broader fuzz/property campaign may be proposed separately if a real residual risk cannot be covered by the finite matrix.

## 8. Golden fixture versioning

- Base fixture ID: `G1-A-NRM-MIN-01`.
- Profile: `G1-NRM-FIXTURE-JSON-v1`.
- Byte length: 736.
- SHA-256: `653e42711fb40ef5196a2525b300a48e3727978b3a3d573e72a6f2ffbcc21421`.

Any change to fixture content, serialization options or canonical byte encoding requires:
1. a new fixture version;
2. a new digest;
3. a written reason;
4. review of every test that consumes the fixture;
5. updated traceability documentation.

Never replace the expected digest without inspecting the exact changed bytes and accepting the semantic reason.

## 9. Stage-A acceptance implications

The test design is sufficient without a property-testing dependency when:
- all listed finite matrices are represented;
- all required NRM cases are collected and pass;
- all additional validator-return subcases pass;
- graph-count and non-graph invariants pass;
- fixture mutation isolation is demonstrated;
- child-process import isolation is demonstrated;
- no expected result is circular.

The tests are still design-only until explicitly approved, implemented and executed. No pass status can be claimed from this document.

## 10. Current state and next batch

- No fixture or test was created.
- No property/subTest matrix was executed.
- No dependency was added.
- G1-A remains PENDING OWNER APPROVAL.

**Next Batch 479 — D-01 G1 Stage-A Normalizer Change Pseudocode, Review Diff Boundary and Rollback Safety.**

- Convert the agreed normalizer behavior into function-level pseudocode without writing source code.
- Define minimal control-flow and exception-handling changes.
- Specify exact before/after behavior for all NRM and additional validator cases.
- Define safe rollback behavior that cannot restore fail-open graph acceptance.
- Documentation-only; no source/test edit, test execution or implementation.
