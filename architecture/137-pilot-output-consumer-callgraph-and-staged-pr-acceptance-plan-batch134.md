# 137 — Pilot Output Consumer Call-Graph, Lesson-Context Limits & Staged PR Acceptance Plan (Batch 134)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 134 — End-to-end pilot output consumer and release-path reconciliation  
**Document ID:** MINDLOOM-PILOT-OUTPUT-CONSUMER-RELEASE-137  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — read-only source audit and PR plan  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 128–136  
**Scope:** trace the two pilot outputs from handler through validation, lesson-context serialization, API response and frontend consumption; identify common-mode verification, silent output loss, compatibility changes and exact staged PR acceptance criteria.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed. No repository tests were run.

---

## 0. Executive finding

The previous source-parity audit covered handler and model fields. This audit follows the complete learner-visible path and finds a second class of blockers:

1. **Base conversion can execute successfully but its result may never reach the teacher model.** `format_engine_context()` serializes the full result and returns an empty string when the encoded context exceeds 6,000 characters. A maximum-length hex→binary result can contain 16,384 digits, so the entire computation context is silently dropped.
2. **The current base-conversion result can also fail during context serialization.** The result contains a 4,933-digit Python integer. The current `json.dumps(..., allow_nan=False)` call is subject to CPython's 4,300-digit integer-to-decimal conversion limit and returns an exception caught by `format_engine_context`, which then returns an empty string.
3. **The API response carries `engine_execution`, but the frontend's Lesson type does not model or render it.** The frontend reads lesson steps; it does not display raw capability output fields. If the calculation is not incorporated into the generated lesson, the learner has no separate result surface.
4. **The existing output-validator checks are not independent oracles.** Kinematics uses the same float equations and operation structure as the handler. Base conversion repeats Python `int(value, base)` and repeated `divmod` conversion, matching the production algorithm. These are useful consistency checks, but common-mode failures remain possible.
5. **Output v1→v2 changes require coordinated migration across the output validator and teacher context formatter.** The frontend currently does not directly read the pilot result fields, but that does not make the change safe: the backend lesson-generation context and API response are consumers.
6. **Explicit subject selection still overrides direct capability routing.** The main API currently changes a non-general selected subject to `domain_query`, discarding a QuestionRouter-selected direct capability. This is an independent reachability gate and requires the owner decision already recorded as CCM-D55/CCM-D60.

The implementation must not treat a successful handler execution as proof that the learner received or understood the calculation.

---

## 1. End-to-end source call graph

### 1.1 Current path

```text
POST /api/lesson
  └─ api/index.py::_create_lesson
      ├─ QuestionRouter(ai).understand(question)
      │   └─ static _ENGINE_CONTRACTS + model-proposed engine_payload
      ├─ explicit subject override (if subject != general)
      │   └─ sets engine_capability = domain_query
      ├─ TaskPlanner().plan(route)
      │   └─ capability_catalog + manifest_hash binding
      └─ ExecutionOrchestrator.execute(route, plan)
          ├─ validate plan and manifest
          └─ GlobalCore.route(subject, capability, payload)
              └─ DemandDrivenSubjectEngine.execute(...)
                  └─ physics_engine._kinematics OR ict_engine._convert
          └─ EngineOutputValidator.validate(...)
      ├─ format_engine_context(execution, max_chars=6000)
      │   ├─ keep successful + display_allowed results
      │   ├─ json.dumps(accepted[:3], allow_nan=False)
      │   └─ return empty string if serialization fails or >6000 chars
      ├─ AIEngine.generate_lesson(..., engine_context=...)
      └─ response includes route, plan, engine_execution and lesson

Frontend app/page.tsx
  ├─ POST /api/lesson
  ├─ parses response as Lesson
  ├─ stores lesson response
  └─ renders lesson.steps (say/draw/sequence)
     └─ does not read or render engine_execution capability fields
```

The API path is source-confirmed in `api/index.py`, `src/engines/question_router.py`, `task_planner.py`, `execution_orchestrator.py`, `global_core.py`, `demand_driven_subject_engine.py`, `output_validator.py`, `src/ai_engine.py` and `app/page.tsx`.

### 1.2 Route-selection reachability

In `api/index.py::_create_lesson`, a non-general UI-selected subject takes precedence:
- `route["subject"] = selected_subject`;
- `route["engine_capability"] = "domain_query"`;
- `route["engine_payload"] = {"query": payload.question}`.

This currently discards a direct `linear_kinematics` or `base_conversion` proposal even when the selected subject matches the proposal's subject. The UI defaults selected subject to `general`, so the auto-routing path can still propose a capability when general is selected; however, a learner who deliberately chooses Physics or ICT does not follow the same direct-capability path.

**Release implication:** a test that calls QuestionRouter/ExecutionOrchestrator directly with `subject=general` does not prove the real UI path works for explicit Physics or ICT selection.

Do not change this behavior in the schema PR without owner approval of CCM-D55/CCM-D60. The route fix must be a separately reviewable, separately approved change.

---

## 2. Base conversion — learner-visible output failure modes

### 2.1 Full-result serialization cap

Source: `src/ai_engine.py::format_engine_context(execution, max_chars=6000)`.

The formatter:
- gathers up to three successful, display-allowed capability results;
- serializes the full result object using compact JSON;
- returns the serialized text only if its length is <=6,000 characters;
- otherwise returns an empty string.

The base-conversion handler returns the entire target representation in `result`. A 4,096-digit hexadecimal input can produce a 16,384-digit binary output. Therefore the full result is greater than the 6,000-character context ceiling and the formatter drops the entire calculation rather than truncating it, summarizing it or returning a structured overflow status.

**This is a functional output-loss condition, not merely a performance concern.**

Required design:
- separate the canonical exact computation result from the LLM teaching-context projection;
- the teacher context must contain only bounded, useful fields (e.g. source/target bases, bounded prefix/suffix, exact digit count, and a safe explanation of the algorithm);
- do not place the full 16K-digit string in the LLM prompt;
- if the product must show the complete conversion, expose it through a separate bounded learner-visible result/artifact surface with pagination/copy/export semantics;
- never claim the complete conversion was shown when only a preview was passed to the teacher;
- add explicit `result_truncated_for_context` / `full_result_available` semantics in the response contract, or an equivalent versioned artifact reference;
- output byte caps must apply before response serialization and persistence.

### 2.2 CPython integer conversion failure in context serialization

The formatter calls Python `json.dumps` on the result object. The legacy result contains `decimal` as an arbitrary-precision Python integer.

For the 4,096-hex-digit all-F input, the decimal integer has 4,933 digits. CPython 3.12's documented default integer-to-decimal-string limit is 4,300 digits. The context serialization can therefore raise ValueError before the 6,000-character size check. The current formatter catches TypeError/ValueError/OverflowError and returns `""`.

The result is silently omitted from teacher context even when its target-base `result` string itself is short enough.

A local Python verification of the exact integer shape reproduced the default 4,300-digit conversion error when serializing the 4,933-digit integer with `json.dumps`. The target runtime remains Python 3.12.0 per Render configuration.

**Required fix in a future approved PR:** the output adapter must convert the integer into a safe exact representation without invoking an unbounded/global int-to-string setting. The full result must be bounded and learner delivery separated from prompt context.

### 2.3 Response serialization and frontend visibility

The API response includes `engine_execution` as a sibling to `lesson`. The frontend's `Lesson` TypeScript type contains `ok`, `error`, `lesson`, `route`, `session` and `saved`; it does not define an `engine_execution` result model. The page stores the response but renders lesson steps.

Consequences:
- the raw capability output is not currently a first-class UI result panel;
- the generated lesson context is the practical route by which calculations become learner-visible;
- when `format_engine_context` returns empty, there is no evidence the learner received the computed value;
- API response serialization of the legacy large integer must still be tested because the endpoint returns the complete result object.

Do not assume that including an extra field in the API JSON response means the frontend displays it.

---

## 3. Kinematics — canonical output and teacher context

### 3.1 Current validated result

Current handler output contains:
- three echoed SI input fields;
- final velocity;
- displacement;
- nullable average velocity at zero time;
- two equation strings;
- one assumption string.

The output validator recomputes:
- `u + a*t`;
- `u*t + 0.5*a*t*t`.

The teacher context formatter serializes the whole result, including equation and assumption strings. Existing lesson-context tests assert that the prompt receives `linear_kinematics` and `final_velocity_m_s`.

### 3.2 Canonical output migration

The approved architecture direction is:
- `formula_ids` for the two canonical formulas;
- `assumption_id` for the one-dimensional constant-acceleration assumption.

The lesson generator should not be expected to infer the meaning of opaque IDs. A code-owned formula/assumption presentation catalogue should map these stable IDs to:
- canonical symbolic equation;
- localized display label;
- concise meaning;
- dimensional description;
- limitations/assumptions.

This presentation catalogue is not a second formula identity registry. The IDs remain canonical in document 40; the catalogue is a renderer/prompt projection keyed by those IDs.

The formatter should produce a bounded teaching context from:
- validated numeric inputs/outputs;
- formula IDs plus approved display metadata;
- assumption ID plus approved display metadata;
- validation/release status;
- bounded checks/warnings.

Do not pass arbitrary handler text as formula provenance. Do not replace stable IDs with LLM-generated formula names.

### 3.3 Numeric display and rounding

The output model and lesson context must preserve exact raw computation values until the presentation boundary. Display rounding must use the existing precision/significant-figure policy (document 87 / D23), not ad hoc formatting inside `format_engine_context`.

At `time_s == 0`:
- `average_velocity_m_s` must remain null in the canonical calculation result;
- the teacher context may explain that average velocity is undefined for a zero-duration interval;
- it must not serialize null as 0 or omit the field silently.

---

## 4. Verification independence audit

### 4.1 Kinematics

Current `output_validator.py` calculates the same two formula expressions as the production handler, using Python float and the same operation order. It is a second code path, but not an independent mathematical oracle.

Risks:
- a shared formula misunderstanding can appear in both;
- a shared floating-point rounding behavior can make the same wrong assumption;
- no exact rational reference is used by this validator.

Required verification layers:
1. Pydantic output structure/invariants;
2. existing deterministic recomputation (retained but labelled internal consistency);
3. independent Fraction-based oracle for exact fixture inputs;
4. metamorphic properties and dimensional checks;
5. learner-release policy requiring all relevant checks.

Do not label layer 2 as external or fully independent verification.

### 4.2 Base conversion

Current `output_validator.py` recomputes with:
- `int(str(input_payload["value"]), int(input_payload["source_base"]))`;
- repeated `divmod(number, target)`;
- the same uppercase alphabet.

This mirrors the production handler's `int(raw, source_base)` and repeated `divmod` implementation. It is useful as a second call site and checks output consistency, but it is not an algorithmically independent oracle.

Required oracle:
- digit-by-digit source accumulation that does not call Python `int(value, base)`;
- separately implemented target encoder;
- exact round-trip property;
- all 16 radix pairs;
- maximum input and output tests;
- output serialization boundary tests.

The independent oracle must not call the production handler, reuse its conversion helper, or share the same conversion primitive as its sole expected-value source.

### 4.3 Reclassification of existing evidence

The current tests `test_kinematics_is_independently_recomputed` and `test_base_conversion_is_independently_recomputed` should be described as **independent code-path consistency checks**, not independent external oracle coverage. Keep them; do not discard useful checks. Change only the evidence label when the future implementation is approved.

---

## 5. Existing test coverage and missing acceptance cases

| Existing test file | What it proves | What it does not prove |
|---|---|---|
| `tests/test_subject_engine_capability_matrix.py` | Typical positive execution for both pilots | Strict schemas, unknown fields, output migration, full API route |
| `tests/test_output_validator.py` | Current output shape and deterministic recomputation | Independent oracle, new output v2, large output serialization |
| `tests/test_engine_lesson_context.py` | Successful outputs reach teacher prompt; failed/blocked results are excluded; context length and non-finite guards | 4,933-digit integer handling, 16,384-digit output handling, summary/artifact delivery |
| `tests/test_question_router.py` | Router proposal and grounding behavior | Actual UI-selected subject route parity |
| `tests/test_capability_catalog.py` | Read-only manifest catalogue behavior | Generated typed schema/digest determinism |
| `tests/test_demand_driven_subject_engine.py` | Lazy loading, required-field presence, disabled capability, invalid handler result | Pydantic model validation and adapter invocation order |
| `app/tests/e2e/lesson-playback.spec.ts` | Playback/UI path | Direct calculation result panel and max base-conversion result |

### Required missing tests

- base-conversion 4,096-character all-F hex input under Python 3.12 default digit limit;
- `format_engine_context` receives that legacy result and has an explicit bounded result rather than silent empty context;
- target-binary output 16,384 digits does not enter the LLM prompt;
- full output artifact/pagination/copy behavior if product requires full result;
- API endpoint serializes maximum result without an integer-string ValueError;
- v1 and v2 outputs compare exactly during shadow;
- formula/assumption ID mapping accepts only approved exact handler output;
- formula display catalogue localizes without changing stable IDs;
- no raw capability result is shown unless output release state permits it;
- explicit Physics/ICT UI selection route behavior is separately tested after owner approval;
- handler invocation count is zero for invalid input and exactly one for valid input;
- shadow validation does not invoke the handler a second time.

---

## 6. Recommended learner-output architecture

Separate three artifacts:

### A. Canonical computation result
- exact machine-readable output;
- versioned output schema;
- stable formula/assumption IDs;
- exact decimal string for big integers;
- no LLM-generated edits;
- explicit output-size and completeness state.

### B. Teacher-context projection
- bounded to the existing prompt budget;
- only fields needed to explain the method and result;
- safe preview for very long output;
- formula/assumption IDs resolved through code-owned presentation metadata;
- release status and warnings preserved;
- never silently empty when a successful calculation is too large—return a typed context omission/truncation reason.

### C. Learner-visible result presentation
- ordinary calculations can appear in the teaching board;
- large output must be presented separately with explicit full/preview state;
- copy/export/pagination must operate on the canonical result, not an LLM paraphrase;
- a preview must not be labelled as the full output;
- if the full result cannot be shown under the current UI contract, reject/limit the input before claiming successful learner delivery.

These artifacts must share one execution ID and output digest so the board, API response and optional artifact cannot disagree.

---

## 7. Staged pull-request plan and acceptance criteria

This is the proposed sequence after explicit owner approval. Do not combine all stages into one large PR.

### PR 0 — Decisions and frozen contract (documentation-only)

Files:
- architecture decision register;
- docs 130–137;
- source snapshot/consumer matrix.

Acceptance:
- D01 resolved or kinematics explicitly remains shadow-only;
- kinematics output v1 approved;
- base conversion v2 approved;
- 4,933-digit limit correction recorded in all canonical indexes;
- bounded decimal conversion vs lower input ceiling chosen;
- formula display metadata ownership decided;
- explicit-subject behavior separately approved;
- rollback owner and migration window recorded.

No runtime code.

### PR 1 — Typed pilot models and static adapter metadata

Files:
- `src/contracts/capabilities/physics.py`;
- `src/contracts/capabilities/ict.py`;
- code-owned rule modules;
- `physics_engine.py`;
- `ict_engine.py`;
- `demand_driven_subject_engine.py`;
- static adapter registry.

Acceptance:
- Pydantic/JSON Schema shared fixture parity;
- exact strict type policy;
- no bool-as-number;
- no implicit string coercion;
- unknown fields rejected;
- model refs preserve existing CapabilitySpec positional constructor compatibility;
- invalid input calls handler zero times;
- valid input calls handler exactly once;
- adapter mapping is static and fails closed;
- all existing legacy tests remain green.

No route behavior or public output migration.

### PR 2 — Canonical output adapters and output validation

Files:
- pilot output adapters;
- `src/engines/output_validator.py`;
- `tests/test_output_validator.py`;
- independent oracle fixture modules.

Acceptance:
- kinematics outputs formula_ids/assumption_id;
- base conversion v2 output has decimal_text string;
- v1/v2 shadow parity exact;
- 4,933-digit decimal path works under default Python 3.12 guard or max input reduced;
- independent oracles do not reuse production conversion primitives;
- output size checked before serialization;
- release is blocked on any schema/oracle failure.

No learner-visible UI change yet.

### PR 3 — Generated CCM and planner/router parity

Files:
- `src/engines/capability_catalog.py`;
- `src/engines/question_router.py`;
- `src/engines/task_planner.py`;
- `src/engines/global_core.py`;
- `src/engines/execution_orchestrator.py`;
- generated CCM artifacts.

Acceptance:
- models are the single typed schema source;
- manifest/JSON Schema generated deterministically;
- adapter IDs resolve through a static allowlist;
- no duplicate hand-maintained field contracts remain after migration;
- stale manifest/schema digest rejected;
- same-subject, cross-subject, general and missing-input cases tested;
- no handler runs when plan/schema/ownership validation fails.

Explicit subject override change only if its own approval is recorded.

### PR 4 — Teacher context and learner-visible result

Files:
- `src/ai_engine.py::format_engine_context`;
- formula/assumption presentation catalogue;
- `api/index.py`;
- `app/page.tsx` and typed response model if a result panel is approved;
- `tests/test_engine_lesson_context.py`;
- API/e2e tests.

Acceptance:
- teacher context contains canonical IDs plus code-owned readable display metadata;
- no full large integer/string enters prompt context;
- context truncation is explicit, not silently empty;
- full conversion result is available through the approved UI/artifact path or input ceiling is reduced;
- zero-time null semantics preserved;
- API response is JSON serializable at maximum accepted input;
- UI does not display unverified or blocked outputs;
- complete lesson E2E works with both pilots.

### PR 5 — Lock, CI and controlled rollout

Files:
- `requirements.in` and generated exact lock;
- Render/CI build configuration if required;
- contract/route/API tests;
- generated schema and manifest artifacts.

Acceptance:
- exact Python 3.12 + Pydantic/FastAPI/Starlette dependency lock;
- clean install and deterministic artifact generation;
- all unit, contract, API and e2e tests pass;
- independent oracle suite passes;
- resource and response-size profile measured;
- shadow telemetry privacy and retention approved;
- kill switch and rollback bundle verified;
- staging enforcement succeeds;
- canary approved separately;
- production admission approved separately.

No merge or deployment is implied by this plan.

---

## 8. Rollback and failure semantics

- If PR 1 fails: revert model metadata and keep legacy handler behavior.
- If PR 2 fails: keep output v1 and do not expose v2.
- If PR 3 fails: keep route behavior unchanged; no fail-open bypass once enforcement is enabled.
- If PR 4 fails: do not claim calculation delivered; use clarification/conceptual fallback and preserve the exact execution failure state.
- If PR 5 fails: remain in staging/shadow; do not canary or deploy.
- Base conversion v2 rollback must restore the entire consumer bundle, not only the handler.
- Kinematics formula IDs and output schema must be rolled back together with formatter metadata and validator rules.

Never silently return an empty teacher context for a successful-but-too-large result while preserving a learner-facing success claim.

---

## 9. Owner decision package — exact decisions requested

| Decision | Required owner answer | If unresolved |
|---|---|---|
| D01 | Physical magnitude envelope and approved input domain | Kinematics not admitted |
| CCM-D61 | Kinematics canonical output v1 + exact adapter mapping | Kinematics stays legacy/shadow |
| CCM-D62 | Base conversion output v2 and breaking migration | Keep v1 |
| CCM-D63 | 4,933 decimal / 16,384 binary output ceiling | Do not claim maximum accepted output |
| New ICT decision | Bounded decimal conversion algorithm or lower hex input limit | Base conversion maximum remains blocked |
| New UI decision | Full output panel/artifact vs conservative inline ceiling | No claim that full conversion is learner-visible |
| CCM-D55/60 | Preserve same-subject direct capability on explicit subject selection | Explicit Physics/ICT selection remains domain_query |
| CCM-D39 | Exact dependency lock approval | No reproducible implementation |
| CCM-D83/84/86/88 | Shadow thresholds, canary, legacy expiry, v2 migration window | No enforcement/canary |

Owner approval is required for the decisions that alter public behavior or accepted input/output shape.

---

## 10. Exit state

| Area | Status |
|---|---|
| Main source call graph | FIRST-PASS COMPLETE |
| Frontend direct capability-result consumer | No direct consumer found in `app/page.tsx`; lesson steps are rendered |
| Teacher-context consumer | CONFIRMED |
| Base conversion 6,000-char context loss | CONFIRMED from source-level bound |
| Base conversion 4,933-digit JSON context failure | CONFIRMED by CPython integer conversion behavior |
| Kinematics formula-ID presentation mapping | REQUIRED, NOT IMPLEMENTED |
| Current output validator independence | Reclassified as internal consistency, not independent oracle |
| Full learner-visible large result path | NOT ESTABLISHED |
| Explicit-subject pilot reachability | BLOCKED by current override |
| API max-result serialization test | NOT PRESENT |
| Independent oracle implementation | NOT DONE |
| PR acceptance plan | DOCUMENTED |
| Owner decisions | NOT GRANTED |
| Code/tests/dependencies/DB/merge/deployment | UNCHANGED |

**Final status:** IN_RESEARCH / DRAFT. This batch closes the output-consumer call-graph research pass and turns the remaining work into separate, acceptance-gated PRs. No implementation approval or production admission is implied.

---

## 11. References

### Repository source (audited main commit)

- [api/index.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/api/index.py)
- [app/page.tsx](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/app/page.tsx)
- [src/ai_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/ai_engine.py)
- [src/engines/output_validator.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/output_validator.py)
- [src/engines/execution_orchestrator.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/execution_orchestrator.py)
- [tests/test_engine_lesson_context.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/tests/test_engine_lesson_context.py)
- [tests/test_output_validator.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/tests/test_output_validator.py)
- [tests/test_subject_engine_capability_matrix.py](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/tests/test_subject_engine_capability_matrix.py)

### External technical reference

- Python 3.12 integer conversion limit: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation
- RFC 8785 large-number representation and IEEE-754 requirements: https://www.rfc-editor.org/rfc/rfc8785.html
