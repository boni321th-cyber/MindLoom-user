# D-01 Graph Capability Dependency Contract, Fail-Closed Validation and Worker Readiness Evidence — Batch 431

**Document ID:** MINDLOOM-ARCH-436  
**Research batch:** 431  
**Status:** IN_RESEARCH / DRAFT — end-to-end source audit and target contract; no implementation or tests created  
**Application source baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Documentation branch:** `docs/mindloom-architecture-plan`  
**Parent:** Documents 430–435  
**Decision:** D-01 graph capability contract remains PENDING owner approval

---

## 1. Executive result

The graph capability currently has four separate contracts that do not join end-to-end:

1. **Expression validation:** `AIEngine._normalize` treats a missing optional graph validator (`_clean_expr is None`) as permission to accept graph expressions.
2. **Computation:** the shared `graph_engine` handler lazily imports `graph_lesson`, which requires NumPy and SymPy. If these packages are unavailable, execution fails.
3. **API lesson response:** the API still proceeds to AI lesson generation after a planned graph execution fails; the failed execution is omitted from engine context, so the model may produce a new graph-labelled draw without trusted graph geometry.
4. **Current Next.js renderer:** its lesson type contains only draw type/content/expression. For `type=graph`, the board renderer displays the content as a text `<pre>`; it does not render the graph-engine's structured `step.graph` points. The separate Python `LessonPlayer.generate_html` can render graph objects with JSXGraph, but the current API and Next page do not wire that renderer into the live path.

Therefore, a successful API response or successful graph-engine unit test does not establish that a learner receives a verified, visible graph. The graph tool may compute structured graph data in the extended test environment, while the current web client receives a different lesson schema.

**Architecture decision required:** one versioned graph capability contract must cover expression parsing, dependency readiness, computation, independent output validation, API serialization and the actual browser renderer. Missing validation or computation dependencies must fail closed. Text-only fallback may remain available, but it must not be labelled or counted as a successful graph.

No source, frontend, tests, dependency, worker, CI or deployment change is authorized by this research document.

## 2. Source snapshot and evidence

Application source baseline: `9fc8cbb210a758fcd88481487e007f64ad81f6ac`.

| Path | Blob SHA | Relevant source fact |
|---|---|---|
| `src/engines/graph_spec.py` | `7c322402c12a6594478deed1413ca51a67626f49` | Imports NumPy/SymPy; expression cleaner; SymPy parse/lambdify and sample arrays |
| `src/engines/graph_lesson.py` | `0c1d71ee0215b7ec10c6439358c74de4de6a14a8` | Builds staged lesson with `step.graph` structured geometry |
| `src/engines/graph_topic.py` | `6c94fa5460b4fa36654a2bcd5b9d363ee98162e4` | Direct SymPy graph-topic lesson path |
| `src/engines/engine_registry.py` | `92ffa773d1ffc447bb87d98f334a791b5337991c` | Global graph tool handler imports graph_lesson lazily |
| `src/engines/execution_orchestrator.py` | current main source | Executes graph_engine only when present in the validated plan |
| `src/engines/output_validator.py` | `8801dbb55406bb51b5f92f52933346db778960a6` | Graph output shape/finite-array validation |
| `src/ai_engine.py` | `70a6e7adb727831abadb1bfc74843815a259e15f` | Optional _clean_expr import and permissive graph fallback |
| `api/index.py` | `418c4da1f63e35c30fdbff17db2b27f409cc2ca1` | Lesson route executes planner/orchestrator, then continues to AI generation |
| `app/page.tsx` | `f7d68ad56c91dab01ecaef646b1252cc7ca33fc1` | Next.js lesson type and current boardMarkup renderer |
| `src/engines/lesson_player.py` | `f820d3a1a3a363a36ce4224b59649144520e9220` | Separate HTML renderer consumes `step.graph` and embeds JSXGraph CDN |
| `package.json` | current main source | Next dependencies include KaTeX, but no JSXGraph package |
| `tests/test_engine_registry.py` | `db273ee684a81c5242cf63791b7d714dc388df89` | Positive graph-engine orchestrator test |
| `tests/test_output_validator.py` | `449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44` | One malformed graph-array rejection test |
| `tests/test_lesson_graph_normalization_safety.py` | `ec259c60cec9eca83d146ad358d742d26296c3f8` | Tests finite/default axis bounds, not missing-validator behavior |
| `app/tests/e2e/lesson-playback.spec.ts` | `2d1bf54d8587320f20d7eae4827344d5a7574610` | Lesson playback E2E; no graph-render assertion found |

The current tree was enumerated from the pinned main commit. It contains `app/page.tsx`, `app/lesson-audio.mjs`, and the Python graph/lesson modules, but no standalone Python web UI entrypoint. The API module does not import `src.engines.lesson_player`.

## 3. Actual graph execution path

### 3.1 Question routing and plan creation

- QuestionRouter's model prompt asks for `graph_expression` as a single-variable function expression copied verbatim from the learner's question.
- TaskPlanner adds the shared `graph_engine` capability when `route.graph_expression` is present.
- The plan is checked before execution; ExecutionOrchestrator only executes candidates included in the validated plan.
- EngineRegistry's graph handler imports `graph_lesson_steps` inside the handler function, passes the expression to it and returns `steps` plus the engine label.

This is a global shared tool, not one of the 25 subject-engine modules. Its dependency owner must be recorded separately from subject-specific optional adapters.

### 3.2 Computation and data shape

`graph_spec.build_graph`:
- applies a string cleaner with an 80-character expression limit;
- allows a restricted set of symbols/functions;
- parses with SymPy;
- samples the function with NumPy;
- rejects non-finite values and magnitudes above its configured bound;
- defaults to 240 x/y samples;
- emits bounds, points and normalized expression metadata.

`graph_lesson_steps` converts this result into staged teaching steps. Each step contains:
- `say`;
- `text`;
- `graph`, including sampled x/y arrays and drawing state;
- optional `hold`.

The staged graph is not simply an expression string. It is a structured geometry/animation contract.

### 3.3 Output validator boundary

The current `_valid_step` verifies:
- a non-empty spoken `say`;
- `text`, if present, is a string;
- `graph`, if present, is a dictionary;
- if either x or y arrays is present, both are lists with equal lengths and finite numeric values.

The graph_engine branch requires a non-empty `steps` list and applies `_valid_step` to each step.

Gaps:
- graph geometry is optional, even for graph_engine;
- there is no graph-specific sample-count maximum;
- x ordering/monotonicity is not checked;
- x bounds and y bounds are not reconciled with the samples;
- `xmin < xmax` is not required by this validator;
- graph point/marker/curve state is not fully typed or range-checked;
- a step with only speech/text can pass as a graph lesson;
- the validator does not independently recompute the plotted samples from the original expression.

This is shape checking, not proof that the graph is mathematically correct.

## 4. Confirmed fail-open validation path

At import time, `src.ai_engine` attempts:

- import `_clean` from `src.engines.graph_spec`;
- on any exception, sets `_clean_expr = None`.

In `AIEngine._normalize`, a graph draw is accepted when:
- expression is a string;
- fewer than two graph draws have been accepted;
- and `_clean_expr is None OR _clean_expr(expr) is not None`.

The `None` branch is not a proof of validity. It is a missing-validator condition. Treating it as success reverses the intended fail-safe behavior.

Separately:
- `graph_lesson.py` imports NumPy and SymPy at module top-level;
- EngineRegistry's graph handler imports graph_lesson only when graph execution is requested;
- if these imports fail, EngineRegistry catches the handler exception and returns an execution error.

The API lesson route calls TaskPlanner and ExecutionOrchestrator, but after execution it only substitutes a special result when status is `no_matching_capability`. For an `execution_failed` result it continues to `AIEngine.generate_lesson`. `format_engine_context` includes only successful, validated executions, so the failed graph execution produces no trusted graph context. The AI may still return a graph draw, and the fail-open `_clean_expr is None` branch may accept it.

**Required rule:** an unavailable graph validator or unavailable graph executor must never produce a successful graph capability status or an accepted graph draw.

## 5. Parser security implications

The current graph cleaner restricts characters, token names, expression length and some exponent forms before SymPy parsing. This is a valuable boundary, but its availability is currently optional and failure is treated as success.

Official SymPy documentation warns that:
- `parse_expr` uses Python `eval` and must not be used on unsanitized input;
- `lambdify` uses `exec` and likewise must not be used on unsanitized input.

References:
- SymPy 1.14 parsing documentation: https://docs.sympy.org/latest/modules/parsing.html
- SymPy 1.14 lambdify documentation: https://docs.sympy.org/latest/modules/utilities/lambdify.html

The current source's whitelist cleaner must therefore remain mandatory before any parse/lambdify path. The absence of SymPy must not bypass validation. This audit does not demonstrate an exploitable payload or arbitrary-code execution; it establishes a fail-open control path and a dependency mismatch that requires adversarial validation before release.

Preferred long-term boundary:
1. a dependency-light expression grammar/AST validator accepts only the declared arithmetic/function grammar;
2. it returns a typed, normalized expression AST or canonical representation;
3. SymPy/NumPy execution consumes only that validated representation;
4. optional package import failure returns an explicit capability-unavailable status;
5. no browser code evaluates a raw expression string.

## 6. API response and current browser contract disconnect

### 6.1 API lesson generation

The API uses `format_engine_context(execution)` to pass only successful, validator-approved computation results into the AI lesson prompt.

If graph execution fails:
- the API does not abort or explicitly downgrade the requested graph capability;
- graph context is empty;
- the AI model can still return a graph draw;
- AIEngine._normalize stores only `type`, `expression`, `content`, `xmin` and `xmax` for graph draws.

The graph engine's precomputed `xs`, `ys`, points and staged graph state are not preserved by that lesson normalizer.

### 6.2 Current Next.js client

`app/page.tsx` declares:

- `LessonStep.draw` with type/content/expression fields;
- no typed `graph` geometry object.

Its `boardMarkup`:
- chooses `draw.content` as the source for graph steps;
- uses KaTeX only for math/equation/formula;
- renders all other kinds, including graph, as a text `<pre>`.

The frontend therefore does not render the structured graph output of `graph_lesson_steps`. It renders the generated expression/content text.

`package.json` has no JSXGraph dependency.

### 6.3 Alternate Python HTML renderer

`src/engines/lesson_player.py` contains a separate `LessonPlayer.generate_html` renderer. Its template:
- expects `step.graph`;
- creates JSXGraph boards and plots using precomputed arrays;
- loads JSXGraph CSS/JS from jsDelivr CDN.

The current `api/index.py` does not import this module, and the Next.js page does not consume its HTML. It is not evidence that the deployed Next.js lesson path can render graphs.

**Conclusion:** computation, AI lesson schema, API response and Next.js renderer are four distinct formats. A graph-engine test cannot prove UI delivery until a single versioned payload is preserved end-to-end.

## 7. Target GraphCapabilityContract v1

The contract must bind all graph stages:

| Layer | Required contract |
|---|---|
| Capability identity | `global.graph_engine`, explicit version and dependency group |
| Input | one normalized single-variable expression; explicit finite x bounds; no inferred data |
| Parser | dependency-independent allowlisted grammar; bounded characters, tokens, depth and exponent |
| Validator | fail-closed; returns normalized AST/canonical expression and validator version |
| Runtime | declared NumPy/SymPy distributions and tested Python/OS ABI; bounded execution time/memory |
| Output | structured GraphLesson with sampled arrays, axes, points, title, curve/marker state and schema version |
| Output verification | finite values, exact shape, bounded array size, monotonic x, domain bounds and independent sample checks |
| API | preserves graph object or explicitly returns text-only degradation |
| Frontend | consumes graph data only; never reparses/evaluates the raw expression |
| Readiness | validator, executor, output verifier and renderer states reported independently |
| Audit | contract hash, dependency inventory, runtime version and verification receipt |

### 7.1 Input grammar

Preserve the current intended domain rather than broadening it accidentally:
- one variable: `x`;
- declared constants: `pi`, `e`;
- declared functions: `sin`, `cos`, `tan`, `sqrt`, `exp`, `log`, `abs`;
- arithmetic operators: addition, subtraction, multiplication, division and bounded integer exponentiation;
- bounded expression length and token/depth/operation counts;
- finite x-axis limits and maximum range.

The grammar should be implemented independently of SymPy availability. No Python calls, attributes, indexing, comprehensions, imports, strings, booleans or unknown names are allowed.

### 7.2 Output schema

A graph lesson step must include both speech/text and a non-empty structured graph object. The graph object should include:
- `schema_version`;
- `xs`, `ys`;
- `xmin`, `xmax`, `ymin`, `ymax`;
- `title`;
- plotted points and labels;
- curve state (`none`, `draw`, `full`);
- new point index, old/new markers and optional interaction metadata.

Validation rules:
- all scalar values finite;
- x/y arrays both present and same length;
- sample count bounded by the contract (current graph builder defaults to 240);
- x samples strictly increasing;
- all x samples within the declared x domain;
- computed y values within an explicit output bound;
- point/marker arrays have fixed maximum lengths;
- every index refers to a valid sample or marker;
- JSON serialization rejects NaN/Infinity;
- payload byte size and total step count are bounded.

The current 240-sample builder default is a source fact, not yet a measured optimal resource budget. Do not raise it without CPU/memory/browser profiling.

### 7.3 Mathematical correctness receipt

A valid shape is not necessarily a correct graph. The graph verifier should:
- recompute selected sample points independently using a separately implemented bounded evaluator or a separately pinned oracle;
- compare against engine output with a documented tolerance;
- include test cases for polynomial, trigonometric, discontinuous, constant, undefined-domain and overflow behavior;
- state sampling limitations: finite sampling cannot prove global continuity or capture every discontinuity.

Do not call a graph "verified" merely because SymPy generated it and NumPy sampled it. Correlated libraries in one computation chain are not independent oracles.

## 8. Capability readiness state machine

Use distinct state fields:

| State | Meaning | Graph draw allowed? |
|---|---|---:|
| DECLARED | Capability exists in registry | no |
| VALIDATOR_READY | Safe expression validator available | not alone |
| EXECUTOR_READY | Required numerical libraries/imports ready | not alone |
| OUTPUT_VERIFIER_READY | Strict graph schema and independent checks available | not alone |
| RENDERER_READY | Active frontend supports GraphLesson v1 | not alone |
| READY | All required stages and contract hashes match | yes |
| DEGRADED_TEXT_ONLY | API can provide explanation but not a graph; degradation explicit | no graph type |
| UNAVAILABLE | Missing dependency, contract mismatch or failed readiness | no |
| FAILED | Runtime/validation failure during this request | no graph success |

The API liveness status remains independent. A healthy web process can coexist with a graph capability that is UNAVAILABLE.

If the requested task requires a graph and the graph capability is unavailable, return a structured capability-unavailable response or a clearly labelled text-only alternative. Never report `executed` or `ready` for the graph in this state.

## 9. Worker and dependency ownership

The current graph handler executes inside the API process through the shared EngineRegistry. The source tree and Render Blueprint do not establish a separately deployed graph worker. The library readiness report labels execution locations `declared_only_unverified`.

Do not describe graph execution as worker-backed until a real worker service, queue/transport, authentication boundary, deployment artifact, health signal, resource budget and retry policy are verified.

Two viable deployment shapes remain open:

### A. In-process optional capability
- NumPy/SymPy installed in the API image;
- graph calls run in the API process;
- explicit CPU/time/memory limits and request concurrency controls;
- all base API imports remain lazy;
- package size and free-tier memory measured.

### B. Isolated graph worker
- API sends validated, bounded GraphJob payload;
- worker installs only science-core graph dependencies;
- worker validates the same contract version and input digest;
- response includes output schema, contract hash and worker build identity;
- API verifies response before returning it;
- job timeout, cancellation, idempotency, queue capacity and worker health are explicit.

No evidence currently proves option B exists. A future worker decision must compare memory and cold-start cost against in-process loading before implementation.

## 10. Current test coverage and missing proof

Existing evidence:
- `tests/test_engine_registry.py::test_executes_graph_engine` checks that a graph-engine orchestration request succeeds and returns steps in the extended test environment.
- `tests/test_output_validator.py::test_invalid_graph_plot_blocked` rejects unequal x/y arrays.
- `tests/test_lesson_graph_normalization_safety.py` checks that infinite, NaN and overflowing axis bounds are replaced with finite defaults.
- `app/tests/e2e/lesson-playback.spec.ts` tests lesson playback but has no graph rendering assertion.
- `tests/test_browser_animation_contracts.py` tests voice-driven handwriting timing, not graph output.

Missing evidence:
- base-only environment with SymPy unavailable;
- NumPy unavailable while SymPy is present;
- graph validator unavailable and explicit fail-closed result;
- API request where graph execution fails but AI generation is still attempted;
- no graph draw is accepted when its verifier is unavailable;
- full structured GraphLesson survives API response serialization;
- current Next.js page renders a graph curve from the structured arrays;
- graph output bounds, monotonic samples and max sample count;
- mathematical independent-oracle checks;
- actual worker location/readiness (if a worker is proposed);
- renderer behavior when graph data is malformed or absent.

## 11. Required future test matrix

| ID | Environment | Scenario | Expected result |
|---|---|---|---|
| GDEP431-01 | Base-only | SymPy absent | graph capability UNAVAILABLE; no graph draw accepted |
| GDEP431-02 | Base-only | NumPy absent | graph capability UNAVAILABLE; no graph draw accepted |
| GDEP431-03 | Partial dependency | SymPy present, NumPy absent | no false READY state |
| GDEP431-04 | Science-core | valid bounded `x**2` | real graph output, schema and independent samples verified |
| GDEP431-05 | Science-core | unknown symbol/function | rejected before SymPy parsing |
| GDEP431-06 | Science-core | overlong/deep/high-exponent input | rejected within bounded time |
| GDEP431-07 | API integration | graph execution raises import error | API returns explicit failure/degradation; no synthetic graph success |
| GDEP431-08 | API integration | successful graph tool | validated graph geometry preserved in lesson/API response |
| GDEP431-09 | Browser E2E | real GraphLesson v1 payload | visible curve, axes, points and labels rendered |
| GDEP431-10 | Browser E2E | missing/malformed graph object | text fallback clearly labelled; no blank/false graph |
| GDEP431-11 | Output validator | unequal, non-finite, unordered, oversized arrays | blocked |
| GDEP431-12 | Worker staging (if implemented) | unavailable worker, timeout, stale contract hash | explicit unavailable/failed state; no stale output displayed |

Use a real deterministic expression and independently computed expected values for graph fixtures. Do not invent mock graph output that is never produced by the real engine.

## 12. Priority findings

| ID | Severity | Finding |
|---|---|---|
| GRAPH431-01 | CRITICAL | Missing optional validator is treated as graph validation success. |
| GRAPH431-02 | HIGH | API continues lesson generation after graph execution failure, allowing a new model-generated graph draw without successful computation context. |
| GRAPH431-03 | HIGH | Graph engine output schema (`step.graph`) is not the same as AI lesson schema (`draw.expression/content`). |
| GRAPH431-04 | HIGH | Current Next.js board renders graph draw content as text; it does not render structured graph arrays. |
| GRAPH431-05 | HIGH | Graph dependency ownership is not represented as a first-class global-tool dependency contract in the base/optional deployment boundary. |
| GRAPH431-06 | MEDIUM | Graph output validator allows graph geometry to be absent and lacks sample/order/domain bounds. |
| GRAPH431-07 | MEDIUM | SymPy parse_expr/lambdify have documented eval/exec warnings; cleaner must remain mandatory and fail-closed. |
| GRAPH431-08 | MEDIUM | Positive graph-engine test and malformed-array test do not prove API-to-browser graph delivery or independent mathematical correctness. |
| GRAPH431-09 | MEDIUM | Standalone Python JSXGraph renderer exists but is not connected to the current API/Next.js path; it also relies on an external CDN. |
| GRAPH431-10 | MEDIUM | No verified dedicated graph worker exists; current source executes the shared tool in-process. |

## 13. Decision sequence

1. Approve the GraphCapabilityContract v1 and fail-closed semantics.
2. Decide whether graph execution belongs in the API process or an isolated worker after resource measurement.
3. Choose one canonical GraphLesson payload and make API serialization preserve it.
4. Choose the active frontend renderer; do not maintain two divergent graph payload formats.
5. Implement the dependency-independent validator and strict output validator.
6. Add base-only, optional-dependency, API integration and browser E2E evidence.
7. Only then mark the graph tool READY in capability readiness.
8. Keep 25 Subject Engine manifests separate; graph_engine remains a global shared tool, not a hardcoded subject/topic engine.

## 14. Status and next batch

Graph capability remains NOT PROVEN end-to-end. The source shows a working graph computation path in an extended dependency environment, but current base-only fallback, API continuation and frontend schema/rendering prevent a production-ready claim.

**Next Batch 432 — D-01 Graph Payload Canonicalization, API Lesson Schema Integration and Browser Renderer Contract.**

- Compare all graph payload shapes and choose one canonical versioned schema.
- Trace the exact API serialization and persistence boundaries.
- Define how the current Next.js board receives and renders graph geometry without evaluating raw expressions.
- Define a clear text-only fallback and no-false-success behavior.
- Add a browser contract/E2E evidence plan without creating dummy fixtures.
- Documentation-only; no source, frontend, tests, dependencies, CI, worker or deployment changes.
