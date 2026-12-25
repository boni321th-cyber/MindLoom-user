# 136 — Two-Pilot Pydantic Source-Parity Audit & File-Level Implementation Plan (Batch 133)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 133 — Pilot model/source parity and implementation sequencing  
**Document ID:** MINDLOOM-PILOT-PYDANTIC-SOURCE-PARITY-136  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source audit and implementation plan only  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Architecture branch:** `docs/mindloom-architecture-plan`  
**Parents:** 24, 26, 32, 40, 128–135  
**Scope:** verify the proposed Pydantic v2 contracts for `physics:linear_kinematics` and `ict:base_conversion` against the actual handlers, route, output validator, Python 3.12 runtime and current dependency declarations; correct contradictions; produce an approval-gated file-level implementation plan.  
**Change type:** Documentation only. No application code, tests, dependency files, lockfiles, database, merge or deployment changed. No repository tests were run.

---

## 0. Executive conclusion

The two pilot model proposals are directionally correct, but **neither is ready to implement unchanged**. This audit found five concrete parity/compatibility issues:

1. **Pydantic strict-number behavior must be made deterministic.** JSON Schema `number` accepts integer and fractional JSON numbers, while Pydantic strict-float behavior differs by validation mode/version. The production route passes a Python dictionary from the router, so the relevant runtime path is Python-object validation. A custom, version-tested number validator is safer than assuming `StrictFloat` matches JSON Schema.
2. **The kinematics output schema is not the current handler output.** The handler returns free-form `equations` and `assumption` strings; the canonical contract requires `formula_ids` and `assumption_id`. An explicit, closed adapter mapping is mandatory.
3. **Base-conversion decimal output has a CPython 3.12 integer-string conversion trap.** The proposed maximum 4,096-hex-digit input represents a 4,933-digit decimal integer. CPython 3.12's default `int`→decimal-`str` limit is 4,300 digits. Therefore the proposed `str(decimal)` adapter fails at the advertised maximum. Do not disable the interpreter-wide safety limit.
4. **The decimal-output ceiling is inconsistent in older docs.** For `16^4096 - 1`, the exact decimal digit count is 4,933, not 4,934. Batch 131 and Batch 132 already state 4,933; the older Batch 127 proposal still contains the incorrect 4,934 value and needs an explicit supersession note.
5. **The output contract changes are breaking changes.** `linear_kinematics` changes output keys; `base_conversion` changes `decimal: int` to `decimal_text: str`. Existing output-validator and response consumers must be inventoried and migrated before enforcement.

**Decision:** keep both pilots in REPORT_ONLY/SHADOW design. Do not generate model classes, alter CapabilitySpec, change handlers, add a lockfile, or enable enforcement until owner approval and the unresolved gates in Section 11 are closed.

---

## 1. Exact source snapshot and audit method

### 1.1 Main branch snapshot

The GitHub branch metadata confirms main at:

`56bb17cee4f6416a10aa33e1bd8664a921ac86aa`

This matches the audited-main commit recorded in documents 128, 130 and 132. The source files were fetched from that exact branch tip during this audit.

Relevant source files and observed blob SHAs:

| File | Blob SHA | Audit purpose |
|---|---|---|
| `src/engines/physics_engine.py` | `532ac1668edc4c65babfef0f270a6125536a85d2` | Kinematics handler and declaration |
| `src/engines/ict_engine.py` | `1beb39a7851f794cff321f6fb0410d99ac65f372` | Base-conversion handler and declaration |
| `src/engines/demand_driven_subject_engine.py` | `c7c86332a13e3eae19970c10f346ea555f179b51` | CapabilitySpec and subject execution boundary |
| `src/engines/capability_catalog.py` | `fec7fbb5365bc224d9609f020cc9f830e32f90c7` | Existing read-only catalogue |
| `src/engines/engine_registry.py` | `92ffa773d1ffc447bb87d98f334a791b5337991c` | Shared global EngineCapability registry |
| `src/engines/output_validator.py` | `8801dbb55406bb51b5f92f52933346db778960a6` | Existing output checks |
| `src/engines/execution_orchestrator.py` | `3a0463ab8c79d04616d205c5a1acbc8ff4bb1124` | Execution and output-validation order |
| `src/engines/global_core.py` | `9837baf2bacd2a62941dbc33e211a4149b9768c4` | Subject engine dispatch |
| `src/engines/question_router.py` | `73ffaa5a51ca28481b00d205ad241b0b1187cf4b` | Static route contract and payload grounding |
| `api/index.py` | fetched from the same main snapshot | API subject-selection override and response envelope |
| `requirements.txt` | `90fda6a87ec984f543e9f3d4bb28be4e973110d3` | Pydantic dependency declaration |
| `render.yaml` | `02f46afd35cf1c6254127a2d6b5ea41846ce4f02` | Target Python declaration and build command |

### 1.2 Runtime/dependency facts

Current `requirements.txt` contains `pydantic>=2.9.0`, not an exact pin. The Render blueprint declares Python `3.12.0` and installs `requirements.txt`.

Consequences:
- Pydantic minor/patch behavior is not reproducibly fixed by the current dependency declaration.
- Strict-validation parity must be verified against the exact pinned version that will be deployed.
- The Python integer string-conversion behavior described below is directly relevant to the declared CPython 3.12 target.
- No target Render build was run or inspected in this documentation-only audit.

---

## 2. Pilot A — physics:linear_kinematics

### 2.1 Current handler contract (source fact)

File: `src/engines/physics_engine.py`, function `_kinematics(p)`.

Required keys:
- `initial_velocity_m_s`;
- `acceleration_m_s2`;
- `time_s`.

Observed behavior:
- Reads all three keys directly.
- Explicitly rejects Python booleans.
- Converts each value using `float(value)`.
- Rejects non-finite converted values.
- Requires `time_s >= 0`.
- Does not impose a physical magnitude ceiling.
- Calculates `v = u + a*t`.
- Calculates `s = u*t + 0.5*a*t*t`.
- Rejects non-finite derived velocity/displacement.
- Returns `average_velocity_m_s = None` at zero time; otherwise `s/t`, checked finite.
- Returns current success keys `ok`, the three echoed inputs, `final_velocity_m_s`, `displacement_m`, `average_velocity_m_s`, `equations` (two strings), and `assumption` (one string).
- Catches KeyError, TypeError, ValueError and OverflowError and returns `ok:false` with `invalid_kinematics_inputs`.

### 2.2 Input-schema parity

The candidate JSON Schema in document 130 uses JSON Schema `number` for all three physical fields, `minimum: 0` for time, and `additionalProperties:false`.

This is structurally sound, but the Pydantic implementation must match its exact accepted set.

**Important Pydantic distinction:** the route calls the orchestrator with an already-parsed Python dictionary. It does not pass the original raw JSON bytes directly to the capability model. Therefore `model_validate(payload)` / Python-object validation is the relevant production path. Pydantic strict behavior can differ between Python and JSON validation modes, and strict-float acceptance must not be guessed from a different mode or version.

**Required numeric validator contract:**
- Accept only exact Python `int` or `float` values at the normalized payload boundary.
- Reject `bool` explicitly (because `bool` subclasses `int` in Python).
- Reject strings, including numeric strings, even though the legacy handler's `float(value)` currently accepts them. This is an intentional schema tightening and must be observed in SHADOW before ENFORCE.
- Convert accepted values to the handler's required float representation only after the approved numeric-domain checks.
- Reject non-finite values.
- Catch integer-to-float overflow explicitly.
- Do not claim that JSON Schema alone enforces finite IEEE-754 values or the domain's physical magnitude limits.
- Keep signed values for initial velocity and acceleration.
- Keep time nonnegative; preserve zero-time semantics.
- Do not add an arbitrary upper magnitude until domain decision D01 is approved.

A simple `StrictFloat` annotation must not be assumed to accept integer JSON numbers identically across Pydantic versions and validation modes. The implementation must have explicit int, float, bool, numeric-string, NaN, Infinity and huge-integer fixtures, and the exact Pydantic version must be pinned.

### 2.3 Numeric precision and D01 dependency

The handler is float-based. A finite input can still produce a non-finite intermediate or result. For example, `a*t*t` may overflow even when `a` and `t` are individually finite.

The existing handler catches non-finite final values, but that is not equivalent to a fully specified input envelope:
- it does not bound intermediate magnitude;
- it does not define acceptable significant figures;
- it does not define measurement uncertainty;
- it does not state whether precision loss from very large JSON integers is acceptable.

The schema must not invent `maximum` values. Until D01 and the numeric precision policy are approved, the input schema remains a candidate and the capability remains non-admitted.

The canonical QuantityEvidence pipeline remains responsible for source text, unit identity, conversion and grounding. The Pydantic model receives normalized SI values; it must not attempt to parse Bangla/English units or infer whether negative acceleration means deceleration.

### 2.4 Output schema and adapter parity

The current handler does **not** return the canonical document-40 fields:
- current: `equations: list[str]`, `assumption: str`;
- canonical candidate: `formula_ids: list[str]`, `assumption_id: str`.

Therefore output validation cannot be wired directly to the current handler result.

Required adapter behavior:
1. Require `ok is True`.
2. Require the equation list to contain exactly the two currently approved strings, in the approved order.
3. Map each exact string to its canonical formula ID.
4. Require the assumption string to equal the approved canonical assumption text.
5. Map it to `KINEMATICS_ONE_DIMENSIONAL_CONSTANT_ACCELERATION_V1`.
6. Reject unknown, missing, extra or changed equation/assumption strings; never infer a formula ID from approximate text.
7. Preserve all numeric values unchanged.
8. Validate the adapted output model, including cross-field invariants.
9. Return the canonical result only; retain the raw handler result only in server-side test/shadow diagnostics if needed, never as a second learner-facing source of truth.

The output model must explicitly encode:
- `average_velocity_m_s` required but nullable;
- at `time_s == 0`, displacement is exactly zero and average velocity is null;
- at `time_s > 0`, average velocity is finite and equals displacement/time within the approved tolerance;
- echoed input values equal normalized inputs;
- all numeric outputs are finite;
- formula IDs and assumption ID are exact constants.

JSON Schema can express the shape and nullability, but it cannot by itself prove the arithmetic relationships. Those require code-owned model validators/domain checks and independent oracle tests.

### 2.5 Existing correctness checks and their limits

Existing tests include:
- `tests/test_output_validator.py`: kinematics recomputation and wrong-output rejection;
- `tests/test_subject_engine_capability_matrix.py`: a positive capability-matrix execution case;
- `tests/test_question_router.py`: router behavior, not full API route execution.

The output validator's existing recomputation is useful, but it is not a replacement for the independent Fraction-based oracle specified in document 131. The new canonical output keys also require the validator and its tests to be migrated.

---

## 3. Pilot B — ict:base_conversion

### 3.1 Current handler contract (source fact)

File: `src/engines/ict_engine.py`, function `_convert(p)`.

Observed behavior:
- Converts `value`, `source_base` and `target_base` to strings and strips surrounding whitespace.
- Requires non-empty `value` with maximum length 4,096 characters.
- Parses bases with `int(source)` and `int(target)`.
- Supports only 2, 8, 10 and 16.
- Validates the source digit alphabet with a base-specific regular expression.
- Parses with `int(raw, source_base)`.
- Converts to the target base using repeated `divmod` and an uppercase digit alphabet.
- Returns `ok:true`, `decimal` (Python arbitrary-precision int), `result`, `source_base`, `target_base`.
- Returns a stable failure object for caught ValueError/TypeError.

Current handler coercion is broader than the proposed typed schema:
- integer or other stringifiable `value` objects may be accepted after string conversion;
- string bases such as `"16"` and whitespace-surrounded base strings may be accepted;
- the candidate contract wants a string value and strict integer radix fields.

This is a deliberate contract tightening, not exact legacy parity. It must be tested in shadow mode against actual route proposals before enforcement.

### 3.2 Canonical input contract

Recommended first-slice semantics:
- `value`: string only; length 1–4,096 before normalization;
- surrounding ASCII whitespace: one explicit, deterministic normalization rule; do not rely on handler-local `strip()`;
- internal whitespace: reject;
- `source_base` and `target_base`: strict integer values only, one of 2, 8, 10, 16;
- booleans and numeric strings for radix fields: reject;
- negative sign: reject;
- source-base-specific digit grammar: validate before big-integer conversion;
- unknown fields: reject;
- output digit alphabet: uppercase A–F;
- leading zeros: accepted as input and normalized away in output.

Pydantic field validation must implement the same trim/grammar/enum policy as the generated JSON Schema projection. Because trimming is a normalization operation, document it with a stable rule ID and keep raw/canonical values separate if the request is derived from learner text.

### 3.3 Exact output-length correction

For a 4,096-character hexadecimal string consisting entirely of `F`:

`N = 16^4096 - 1`

Exact integer inequalities establish:
- `10^4932 <= N < 10^4933`;
- therefore decimal representation length is exactly 4,933 digits;
- binary representation length is exactly 16,384 digits.

Thus:
- max target-binary result length: 16,384;
- max decimal representation length: 4,933;
- the 4,934 value in the original Batch 127 proposal is incorrect;
- the 4,933 value in documents 131 and 135 is correct.

This is an output-length proof, not a CPU/RSS benchmark.

### 3.4 Critical CPython 3.12 conversion failure

The proposed adapter in document 130 uses:

`decimal_text = str(decimal)`

The target Render runtime is Python 3.12.0. CPython 3.12 documents a default 4,300-digit limit for converting an integer to decimal text. The limit exists to mitigate denial-of-service risk from expensive large-integer decimal conversions.

A 4,096-character hexadecimal input can create a 4,933-digit decimal integer. Therefore the proposed `str(decimal)` call fails at the maximum accepted input. This is a deterministic correctness/availability defect in the proposed output adapter.

The same issue can affect default JSON integer serialization if the response encoder must convert that Python integer to decimal text. The exact FastAPI/Starlette serialization path should be covered by an endpoint-level regression fixture; do not assume it bypasses CPython's integer conversion guard.

**Do not solve this by globally setting `sys.set_int_max_str_digits(0)` or raising the interpreter limit for the whole API process.** That weakens a process-wide denial-of-service control and affects unrelated request paths.

Approved options for owner decision:
1. **Conservative input cap:** reduce maximum hexadecimal input length so decimal output never exceeds the deployed interpreter's approved integer-string limit. This is simple but changes the advertised 4,096-character contract.
2. **Bounded decimal conversion adapter:** implement a separately reviewed, bounded integer-to-decimal conversion algorithm (e.g. fixed-size base-10 chunks), cap output digits/bytes before allocation, and benchmark the maximum valid case. It must not rely on the unbounded/global interpreter setting.
3. **Separate representation:** return the exact value as a base-specific string or a structured chunked representation if consumers do not require decimal text; this changes the educational/API contract and requires owner approval.

The recommended first decision is **not** to raise CPython's global limit. Prefer a bounded adapter only after a maximum-case benchmark and exact independent oracle; otherwise reduce the input ceiling. No option is implemented or approved yet.

### 3.5 Existing output validator and consumers

Current `tests/test_output_validator.py` tests the legacy output shape containing `decimal` as an integer. The proposed v2 output uses `decimal_text` as a string. The validator must not silently accept both indefinitely.

Required migration:
- define output v1 and v2 explicitly;
- keep v1 consumer behavior during REPORT_ONLY/SHADOW;
- compare exact integer v1 value with v2 decimal text using an independent conversion/check path;
- migrate all consumers to v2 in a versioned change;
- remove v1 only after consumer inventory and rollback window close;
- validate `decimal_text` grammar and output length before response serialization;
- never convert through float.

### 3.6 Independent oracle

The independent oracle must not use the production `int(value, base)` + repeated `divmod` implementation as its expected-value path.

Use:
- independent digit-by-digit source accumulation;
- an independently implemented target-base encoder;
- exact round-trip source→target→source;
- all 16 source/target pairs;
- invalid digit, sign, whitespace, radix and length fixtures;
- maximum 4,096-character valid input in an isolated benchmark;
- output adapter test under the exact CPython 3.12 setting;
- endpoint serialization test for the largest allowed result.

The oracle must be executed before the output v2 contract can pass.

---

## 4. Cross-pilot Pydantic/JSON Schema parity rules

The following are mandatory for both models:

| Concern | Required rule |
|---|---|
| Model source | Static Pydantic v2 classes referenced by CapabilitySpec; no hand-maintained JSON Schema source |
| Unknown keys | `extra='forbid'` / generated `additionalProperties:false` |
| Strictness | Explicit field validators; no implicit coercion |
| Bool handling | Explicitly reject bool for numeric and integer fields |
| Non-finite values | Reject NaN/±Infinity before handler execution |
| Nullability | Missing, null and present value are three distinct states |
| Defaults | Explicitly declared and versioned; no hidden handler-only defaults |
| Normalization | Named, versioned code-owned normalization rule |
| JSON Schema | Generated projection from the same Pydantic model |
| Semantic invariants | Code-owned validators with stable rule IDs |
| Error mapping | Stable existing ExecutionResult error code + JSON Pointer field path |
| Output | Validate after adapter and before learner-visible release |
| Digests | Compute only after strict parsing, validation and normalization |
| Validation mode | Test Python-object and JSON validation modes; production route mode is authoritative |

Pydantic model tests must assert that every shared fixture receives the same accept/reject outcome in:
1. the JSON Schema validator;
2. Pydantic Python-object validation;
3. the actual GlobalCore/subject execution boundary.

Where a semantic rule cannot be represented in JSON Schema (e.g. arithmetic relation between output fields), record the rule ID and test it separately. Do not falsely report full parity because structural JSON Schema tests pass.

---

## 5. CapabilitySpec and adapter integration implications

Current `CapabilitySpec` is a frozen dataclass with:
- capability_id;
- description;
- loader;
- required_fields;
- version.

It has no typed input/output model references and no adapter metadata. Current `execute()` checks that required keys exist, loads the handler, calls it, and checks only that the handler returned a dict with a boolean `ok`.

Implementation implications:
- preserve existing positional constructor compatibility while adding model/adapter references;
- do not create a second FieldContract or JSON schema registry;
- model references must be static code-owned class references;
- adapter IDs must resolve through a static allowlist, never arbitrary manifest import paths;
- validate before invoking the handler;
- invoke the handler exactly once for a valid request;
- validate the adapted output before release;
- invalid input must result in zero handler calls;
- shadow validation must not invoke the handler a second time;
- retain lazy handler loading and current disabled-capability behavior.

The subject-engine path and shared global EngineRegistry path are distinct. Do not assume adding Pydantic fields to `CapabilitySpec` automatically covers the three shared global tools.

---

## 6. Exact file-by-file implementation plan (not approved for execution)

The sequence below is a planning artifact. Each item requires a separate implementation approval after the relevant gate closes.

### Phase 0 — owner decisions and source freeze

| File/artifact | Planned work | Acceptance evidence |
|---|---|---|
| `architecture/00-architecture-plan.md` | Record D01, kinematics output v1, base-conversion output v2, decimal conversion strategy and owner approvals | Decision IDs, owner, date and scope recorded |
| `architecture/136-...` | Freeze source-parity findings and open questions | All contradictions assigned owner/status |
| Main source snapshot | Record exact main SHA before implementation | All implementation PRs name the audited base SHA |

### Phase 1 — static Pydantic models

| File/artifact | Planned work | Acceptance evidence |
|---|---|---|
| `src/contracts/capabilities/physics.py` (new) | Kinematics input/output models; strict normalized numeric fields; null-at-zero and formula/assumption constants | All KIN fixtures; Pydantic/JSON Schema parity; D01 resolved |
| `src/contracts/capabilities/ict.py` (new) | Base input/output v1/v2 models; radix enum; canonical value normalization; decimal output bounds | All 16 base pairs, invalid and maximum cases; CPython conversion path proven |
| `src/contracts/rules/quantity_rules.py` (new or existing canonical rule module) | Reuse existing QuantityEvidence/unit/semantic rule IDs; no duplicate rule registry | Rule ID traceability to documents 32/40 |
| `src/contracts/rules/base_conversion_rules.py` (new) | ICT-only digit grammar, whitespace normalization, exact decimal-output policy | Stable rule IDs and independent tests |

The directory names follow the Batch 129 proposal and remain subject to the repository's final import/package layout review.

### Phase 2 — declarations and static adapters

| File/artifact | Planned work | Acceptance evidence |
|---|---|---|
| `src/engines/physics_engine.py` | Reference kinematics input/output model classes and reviewed adapter ID in CapabilitySpec | No handler formula/assumption drift; no duplicate required-field list |
| `src/engines/ict_engine.py` | Reference base-conversion input/output model classes and reviewed adapter ID | Strict payload and v1/v2 output parity |
| `src/engines/capability_adapter_registry.py` (new; proposed) | Static code-owned adapter-ID→callable mapping | Unknown adapter ID fails closed; no dynamic import |
| `src/engines/demand_driven_subject_engine.py` | Extend CapabilitySpec compatibly; authoritative validation before handler; output adapter/model validation after handler | Existing positional constructor tests remain valid; invalid payload invokes handler zero times; valid payload invokes exactly once |

If an existing code-owned adapter registry is discovered during implementation, reuse it instead of creating this proposed file.

### Phase 3 — generated CCM and route integration

| File/artifact | Planned work | Acceptance evidence |
|---|---|---|
| `src/engines/capability_catalog.py` | Generate schema IDs/digests and typed model metadata from CapabilitySpec + models | Deterministic manifest; no duplicate source |
| `src/engines/question_router.py` | Replace duplicate pilot field contracts with generated/catalogue references after shadow parity | Grounding and subject ownership tests pass |
| `src/engines/task_planner.py` | Bind plan membership to exact manifest digest and model/schema version | Stale schema/manifest rejected |
| `src/engines/global_core.py` | Authoritative subject-capability validation and dispatch policy | Direct engine path cannot bypass schema |
| `src/engines/engine_registry.py` | Apply corresponding contract rules only to shared-tool entries when their schemas are separately approved | No accidental mixing of 58 subject entries with 3 global tools |
| `src/engines/execution_orchestrator.py` | Ensure one validation→handler→output-validation sequence; no double execution | Invalid payload: zero handler calls; valid payload: one call |
| `api/index.py` | Resolve explicit-subject override only after CCM-D55/D60 approval; preserve same-subject grounded capability or ask clarification | API route matrix and compatibility tests |

### Phase 4 — output validation and consumers

| File/artifact | Planned work | Acceptance evidence |
|---|---|---|
| `src/engines/output_validator.py` | Validate canonical output models and retain independent domain recomputation | Formula IDs, assumption ID, nullability, exact decimal text checked |
| `api/index.py` response path | Confirm JSON serialization of maximum base-conversion output | No integer-string-limit failure; response byte cap |
| Frontend lesson response consumers | Migrate only after consumer inventory | No stale `decimal` or `equations` assumptions |
| `src/engines/lesson_pipeline.py` / renderer | Confirm teaching context consumes canonical formula/assumption IDs correctly | Learner-visible explanation remains correct and source-grounded |

### Phase 5 — dependency, generated artifacts and CI

| File/artifact | Planned work | Acceptance evidence |
|---|---|---|
| `requirements.in` (new) | Declare direct dependencies with reviewed version policy | Reviewed direct dependency set |
| `requirements.txt` | Generate exact Python 3.12 pins/hashes from approved lock process | Repeatable clean install |
| `render.yaml` | Continue using generated lock; change build command only if required by approved lock design | Target build reproducible |
| `contracts/generated/ccm/v1/manifest.json` (generated) | Emit CCM from CapabilitySpec + Pydantic models | Byte-identical repeated generation |
| `contracts/generated/schemas/**` (generated) | Emit JSON Schema 2020-12 projections | Generated output matches Pydantic models |
| `tests/contracts/**` (new) | Shared fixtures, Pydantic/JSON Schema parity, JCS vectors, adapter tests | All golden fixtures pass on exact Python/Pydantic lock |
| `tests/test_output_validator.py` | Update v1/v2 output tests | Legacy compatibility and new output model verified |
| `tests/test_subject_engine_capability_matrix.py` | Preserve broad success coverage and add contract-boundary assertions | All 58 existing cases remain intact |
| `tests/test_demand_driven_subject_engine.py` | Add model validation, adapter, call-count and compatibility tests | Existing CapabilitySpec positional users remain valid |
| `tests/test_capability_catalog.py` | Add generated schema/digest determinism tests | Repeated clean generation identical |
| `tests/test_question_router.py` | Add model proposal/subject ownership/strict type cases | No ungrounded capability proposal passes |
| New API route tests | Add explicit-subject, general mode, same-subject, cross-subject, invalid schema, oversized response and serialization cases | Full successful route E2E and failure semantics pass |

---

## 7. Required acceptance criteria

### 7.1 Kinematics

- [ ] All five positive KIN fixtures from document 131 pass.
- [ ] Missing, extra, bool, numeric-string, null, negative-time and non-finite fixtures fail with stable codes.
- [ ] Python integer and float inputs follow the same documented numeric policy.
- [ ] Huge integer→float conversion is bounded/rejected before unsafe conversion.
- [ ] D01 physical magnitude bounds are approved.
- [ ] At t=0, displacement is 0 and average velocity is null.
- [ ] At t>0, average velocity equals displacement/time within fixed approved tolerance.
- [ ] Handler's legacy equation/assumption strings map exactly to canonical IDs.
- [ ] Unknown handler output strings fail closed.
- [ ] Independent Fraction-based oracle passes.
- [ ] Existing output-validator recomputation passes against the canonical model.
- [ ] The exact API route returns a complete lesson without bypassing subject policy.

### 7.2 Base conversion

- [ ] All 16 radix pairs pass independent fixtures.
- [ ] Invalid digit, sign, whitespace, bool, string radix, unknown key and 4,097-char cases fail consistently.
- [ ] Maximum accepted input is tested in an isolated worker.
- [ ] The decimal output conversion works under default CPython 3.12 integer-string limit, or the input ceiling is reduced.
- [ ] No process-global integer-string limit is disabled or raised to accommodate this endpoint.
- [ ] v1 integer and v2 decimal text are exactly equivalent in shadow fixtures.
- [ ] v2 decimal text is a canonical non-negative digit string.
- [ ] Maximum decimal and target-base output lengths are checked before response serialization.
- [ ] Independent digit-accumulator oracle and round-trip tests pass.
- [ ] All API/frontend consumers are migrated before v2 enforcement.

### 7.3 Shared infrastructure

- [ ] Exact Pydantic/FastAPI/Starlette/Python lock is recorded.
- [ ] JSON Schema 2020-12 is generated from Pydantic; no handwritten duplicate schema is maintained.
- [ ] Unknown fields are rejected.
- [ ] Invalid payload invokes no handler.
- [ ] Valid payload invokes the handler once.
- [ ] Output model validation occurs after adapter and before release.
- [ ] No fail-open legacy fallback after ENFORCE.
- [ ] Manifest digest and schema digest are stable.
- [ ] Shadow telemetry contains no raw learner text, values or payload.
- [ ] API route, response serialization and client compatibility are tested end-to-end.
- [ ] Rollback bundle is tested in staging before canary.

---

## 8. Contradiction and correction ledger

| Location | Earlier statement | Corrected finding |
|---|---|---|
| Document 130, base output length | 4,934 decimal digits | Exact value is 4,933; document 131/135 are correct |
| Document 130, `str(decimal)` adapter | Treats 4,933-digit conversion as safe | CPython 3.12 default limit is 4,300; adapter fails at max |
| Document 130, kinematics strict scalar | Does not define Python int vs float parity | Explicit deterministic validator required |
| Document 130, kinematics output model | Canonical IDs expected | Current handler emits strings; explicit static adapter required |
| Document 131, max decimal fixture | 4,933 digits | Mathematically correct but still conflicts with CPython default decimal conversion ceiling |
| Current `requirements.txt` | `pydantic>=2.9.0` | Not reproducible; exact lock required before parity claims |
| Current `CapabilitySpec` | Required field tuple only | No input/output model or adapter metadata exists yet |
| Current `output_validator.py` | Legacy handler output shape | Must migrate explicitly to canonical output v1/v2 |

---

## 9. Open owner decisions

1. **D01:** approve physical magnitude/input envelope for kinematics; otherwise no final production schema.
2. **CCM-D61:** approve kinematics canonical output v1 and the exact string→formula-ID adapter.
3. **CCM-D62:** approve base-conversion output v2 migration.
4. **CCM-D63:** approve 4,933/16,384 mathematical ceilings after executable exact-boundary fixture.
5. **New decision required:** choose bounded decimal conversion algorithm versus lower maximum hexadecimal input length.
6. **CCM-D39:** approve exact Python/Pydantic/FastAPI/Starlette dependency lock.
7. **CCM-D55/60:** approve explicit-subject route behavior change.
8. **CCM-D83/84/86/88:** approve shadow false-reject threshold, canary cohort/duration, legacy expiry and v2 consumer migration window.
9. Confirm who owns approval for the learner-visible schema and response compatibility changes.

No owner decision is inferred from the existence of a draft proposal.

---

## 10. Source references

### Repository sources (audited main commit)

- [physics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/physics_engine.py)
- [ict_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/ict_engine.py)
- [demand_driven_subject_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/demand_driven_subject_engine.py)
- [capability_catalog.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/capability_catalog.py)
- [output_validator.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/output_validator.py)
- [execution_orchestrator.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/execution_orchestrator.py)
- [question_router.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/question_router.py)
- [api/index.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/api/index.py)
- [requirements.txt](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/requirements.txt)
- [render.yaml](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/render.yaml)

### External technical references

1. Pydantic standard-library type validation and strictness: https://pydantic.dev/docs/validation/latest/api/pydantic/standard_library_types/
2. Pydantic v2.9 strict mode: https://docs.pydantic.dev/2.9/concepts/strict_mode/
3. JSON Schema type semantics: https://json-schema.org/understanding-json-schema/reference/type
4. RFC 8785 JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html
5. Python 3.12 integer string conversion length limit: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation

---

## 11. Exit state

| Area | Status |
|---|---|
| Main source snapshot | VERIFIED at `56bb17cee4f6416a10aa33e1bd8664a921ac86aa` |
| Kinematics handler/input parity | FIRST-PASS AUDITED; magnitude policy open |
| Kinematics output adapter | REQUIRED; not implemented |
| Kinematics Pydantic model | NOT IMPLEMENTED |
| Base input parity | FIRST-PASS AUDITED; strict tightening needs shadow evidence |
| Base output v2 | BREAKING CHANGE; owner approval required |
| Exact decimal output ceiling | 4,933 digits — verified mathematically |
| CPython 3.12 `str(int)` maximum | 4,300 digits by default — source documented |
| Base conversion max-case adapter | BLOCKED until bounded conversion or lower input ceiling selected |
| JCS golden vectors | Existing seven hashes independently re-hashed against their listed canonical UTF-8 strings; no JCS implementation run |
| Independent pilot oracles | SPECIFIED, NOT IMPLEMENTED |
| Target resource benchmarks | NOT RUN |
| API/frontend consumer migration | NOT DONE |
| Exact dependency lock | ABSENT |
| Owner implementation approval | NOT GRANTED |
| Production admission | NONE |

**Final status:** IN_RESEARCH / DRAFT. This audit closes the source-parity research pass and produces an exact implementation sequence, but the two pilots remain blocked from implementation by owner decisions, numeric-domain policy, base-conversion decimal conversion safety, exact dependency lock, oracle execution and route/consumer compatibility. No code, tests, dependencies, database, merge or deployment changed.


---

## Cross-document correction — exact decimal evidence versus float-only v1 handler

A later cross-document reconciliation against canonical document 40 and the D03 decision in document 46 found that the phrase “convert accepted values to the handler's required float representation” in Section 2.2 is only a **temporary compatibility bridge for the existing float-only handler**, not the final canonical numeric representation.

The canonical layering is:

1. Preserve the original source token and lexical precision in QuantityEvidence (`raw_number_text`, `normalized_number_text`, `canonical_value_text`).
2. Preserve exact rational nominal value and exact SI conversion provenance before binary-float conversion.
3. Pydantic validates the normalized capability payload shape and finite JSON-number contract; it does not replace QuantityEvidence or become the numeric oracle.
4. A versioned v1 adapter may convert the exact canonical value to Python float only after checking approved magnitude, exponent, underflow, overflow and representability conditions.
5. A nonzero exact value that converts to 0.0, or a value that converts to infinity, is rejected for the current float-only handler.
6. The exact evidence receipt remains bound to the execution even though the current handler receives a float.
7. A future exact-rational handler would require a separate capability/contract version and independent resource/oracle evidence.

Therefore the Pydantic model is not allowed to discard or overwrite the exact QuantityEvidence. The current float handler is a compatibility implementation, not the source of truth for the learner's original numeric value.

This correction reconciles document 136 with:
- document 40 QuantityEvidence and normalized-input contract;
- document 46 D03/D01/D09;
- document 69/72 exact rational unit conversion and checked growth;
- document 87 lexical precision and uncertainty separation.

No code or tests changed. The correction does not approve D01, D03 or D23.
