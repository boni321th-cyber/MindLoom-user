# D-01 G1 Security/Trust Boundary Review and Graph Authorization Non-Bypass Analysis — Batch 449

**Document ID:** MINDLOOM-ARCH-454  
**Research batch:** 449  
**Status:** IN_RESEARCH / DRAFT — trust-boundary and non-bypass review; no implementation or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–453  
**Decision:** G1 implementation PENDING explicit owner approval

---

## 1. Executive result

G1 has two distinct controls that must both hold:

1. **Execution denial:** the public lesson API must not pass a graph-bearing route to TaskPlanner or ExecutionOrchestrator.
2. **Output denial:** AIEngine normalization must not preserve a model-generated graph draw unless an explicit internal authorization is present. In G1, that authorization is always false.

Either control alone is insufficient:
- route sanitization alone does not stop the model from inventing a graph draw after the route is sanitized;
- output normalization alone does not stop the graph handler from executing and generating graph geometry before the lesson is produced.

The current request schema does not expose a graph authorization field. The current API call to `AIEngine.generate_lesson` is in `api/index.py`; the current normalizer uses module-level `_clean_expr` and currently accepts a graph when that optional validator is missing. The AIEngine instance is cached by the API, so authorization must be per-call and default-deny, not mutable instance state.

G1 is a public lesson-API boundary gate. It does not remove the internal graph handler from EngineRegistry or prove that every internal caller in the repository is disabled. Direct graph handler tests remain separate diagnostics.

## 2. Assets and trust boundaries

| Asset | Trust level | Security requirement |
|---|---|---|
| HTTP LessonRequest | untrusted | only question/subject/level are accepted; no client authorization for graph |
| QuestionRouter output | internal but model-/parser-influenced | graph_expression is a request signal, never an authorization |
| selected-subject override | API-controlled | must not bypass graph denial |
| original route | diagnostic record | preserve unchanged; never execute it when graph requested |
| sanitized execution route | internal policy output | must omit graph_expression |
| TaskPlanner plan | derived internal object | must be generated from sanitized route |
| ExecutionOrchestrator | privileged execution boundary | must receive same sanitized route and matching plan |
| AI model output | untrusted | graph draw must be downgraded by normalizer |
| _clean_expr optional import | dependency-dependent | missing/raising validator must deny, never accept |
| graph authorization parameter | internal-only | default false; never sourced from request/route/env |
| graph_capability metadata | diagnostic output | cannot authorize execution or rendering |
| lesson.visual_status | persisted presentation metadata | cannot authorize graph or be model-controlled |
| EngineRegistry graph handler | internal executable tool | G1 public API must not call it |

## 3. Attack and bypass surface

### 3.1 Request-field injection

Threat:
- client sends `allow_graph_draw=true`, `graph_ready=true`, `graph_expression` or a fabricated `graph_capability` field in the POST body.

Current boundary:
- `LessonRequest` declares question, subject and level only.
- API does not read a client-supplied graph authorization value.
- Pydantic's default extra-field behavior should be confirmed against the pinned runtime version during implementation; G1 must not depend on extra-field rejection for security.

Required:
- no graph authorization field is added to LessonRequest;
- any unknown body field must not affect graph policy;
- no request value can make graph_allowed true;
- test extra fields explicitly and assert default-deny.

### 3.2 Question prompt injection / router extraction

Threat:
- learner asks the model to draw a graph, provides graph syntax, or tries to persuade routing to set graph_expression.

Required:
- router may legitimately identify a graph request;
- graph_requested may become true;
- the API must still create a sanitized execution route;
- the request itself never authorizes execution;
- text lesson generation may continue.

A graph request is not an exploit; treating it as authorization would be the vulnerability.

### 3.3 Selected-subject override

Threat:
- UI-selected subject replaces the router's subject and sets a subject capability/payload; graph_expression remains on the original route.

Required:
- apply graph denial after the selected-subject override;
- preserve selected subject/domain_query payload;
- remove only graph_expression from execution copy;
- do not assume selecting a subject makes graph safe.

### 3.4 Planner/orchestrator split-brain

Threat:
- graph_expression is removed from plan actions but remains on the route;
- TaskPlanner sees sanitized route but Orchestrator sees original route;
- planner and orchestrator receive two independently reconstructed copies.

Required:
- one sanitized object;
- same object identity passed to both components;
- plan created from that object;
- original route never passed to Orchestrator for graph-requested cases;
- plan validation remains strict and unchanged.

### 3.5 Direct graph handler invocation

Threat:
- a future API route, background task or internal helper bypasses the lesson route gate and calls EngineRegistry.execute("graph_engine", ...).

G1 scope:
- direct EngineRegistry graph handler remains registered;
- direct handler unit tests remain;
- G1 only protects the public `POST /api/lesson` path.

Required limitation statement:
- do not claim the graph engine is globally disabled;
- do not claim direct internal callers are protected by the API route copy;
- before any broader release, enumerate all public routes and all call sites that can reach EngineRegistry graph_engine.

### 3.6 Model-generated graph output

Threat:
- model returns `draw.type = "graph"` even when original route has no graph_expression;
- model returns graph after API has removed graph_expression;
- model returns malformed expression or graph metadata in content.

Required:
- default-deny normalizer applies to every API lesson generation;
- missing/raising validator denies;
- graph draw is downgraded to text;
- non-graph math/text draws remain;
- graph samples/coordinates cannot be accepted from model output;
- route-request metadata remains distinct from model-output behavior.

### 3.7 Optional dependency failure

Threat:
- NumPy or SymPy is absent, so importing graph_spec fails and _clean_expr becomes None;
- old condition treats missing validator as valid graph.

Required:
- validator must be callable;
- validator must return approved non-empty canonical expression;
- exceptions fail closed;
- missing dependency never becomes graph authorization;
- root/optional dependency installation state must not change the G1 deny policy.

### 3.8 Cached AIEngine state and concurrency

Threat:
- cached `_ai()` returns a shared AIEngine instance;
- one request mutates `self.allow_graph_draw` or a module-level readiness flag;
- concurrent requests observe another request's authorization.

Required:
- no mutable instance-level graph authorization state;
- no request-dependent global flag;
- per-call default-false parameter only;
- API passes false explicitly;
- no environment feature flag;
- no shared cache entry stores authorization.

### 3.9 Environment and deployment override

Threat:
- `MINDLOOM_GRAPH_ENABLED=true`, optional dependency presence, or deployment configuration accidentally enables graph.

Required:
- G1 has no environment override;
- graph_allowed is a code-level false default for G1;
- package installation is not authorization;
- Render/Vercel config does not enable graph;
- no environment value is accepted from request or route.

### 3.10 Metadata/status spoofing

Threat:
- model outputs `visual_status` or graph_capability fields;
- route carries spoofed status;
- a client echoes metadata back in a later request;
- successful non-graph execution is misinterpreted as graph execution.

Required:
- API overwrites/sets status after normalized model output;
- only API policy code creates graph_capability diagnostic;
- lesson.visual_status is attached after normalization;
- metadata is never used as a gate input;
- graph execution is decided before lesson generation, not from status returned later.

## 4. Authorization parameter review

Batch 446 recommends an optional keyword-only parameter appended after existing generate_lesson parameters, default false.

G1 rules:
- `allow_graph_draw=False` by default in both generate_lesson and _normalize;
- API passes false explicitly;
- the value is not copied from LessonRequest, route, plan, engine_execution, environment or model output;
- no user-facing API schema includes it;
- no instance attribute stores it;
- no class/module global is toggled;
- test-only explicit true calls are isolated and clearly named as internal normalizer branch tests, never used by API.

Security limitation:
A Python boolean parameter is not a cryptographic capability and does not protect against arbitrary compromised server code. It is a narrow fail-closed programming contract. Future graph readiness should use a reviewed readiness receipt/authorization object tied to validated pipeline versions and runtime state, not a loose environment variable or user-supplied boolean.

The future receipt design is outside G1. G1 remains deny-only.

## 5. Call-site and alternate-path audit status

Observed in the pinned source:
- `api/index.py` calls `ai.generate_lesson(...)` in the public lesson path.
- `src/ai_engine.py` defines `generate_lesson` and calls `self._normalize(parsed)`.
- `src/engines/lesson_pipeline.py` and `src/engines/lesson_player.py` contain no generate_lesson or graph authorization call.
- `src/engines/global_core.py` reports `graph_engine` in its `health().shared_global_capabilities` metadata list; this is a health declaration, not evidence that GlobalCore routes to the separate EngineRegistry graph handler. Keep these namespaces distinct.
- `EngineRegistry.build_default_registry` contains a direct graph handler whose import is lazy and which remains available for internal direct calls.

This was a targeted source inspection, not a complete repository-wide call-graph proof. The exact full caller/alternate-route inventory remains a mandatory pre-implementation check. Do not state that the API is the only possible call path until the complete source tree has been searched and each graph_engine/AIEngine call site classified.

## 6. Non-bypass security invariants

- SEC-01: client request fields cannot set graph authorization.
- SEC-02: graph_expression is a request signal, not authorization.
- SEC-03: selected-subject override cannot bypass graph denial.
- SEC-04: original route is immutable.
- SEC-05: same sanitized route goes to planner and orchestrator.
- SEC-06: plan validation remains strict.
- SEC-07: public API never invokes graph_engine in G1.
- SEC-08: AIEngine normalization defaults to graph denial.
- SEC-09: missing/raising graph validator denies.
- SEC-10: model-generated graph draw is downgraded on every API lesson.
- SEC-11: non-graph draw types remain intact.
- SEC-12: authorization is per-call, not mutable shared state.
- SEC-13: no environment or package-presence override enables graph.
- SEC-14: API-owned status cannot be supplied/overridden by model output.
- SEC-15: diagnostic metadata is never an authorization input.
- SEC-16: graph denial does not suppress safe non-graph execution.
- SEC-17: direct internal graph handler remains explicitly out of G1 public-API guarantee.
- SEC-18: no unverified graph geometry is returned or persisted.

## 7. Security negative-test matrix

| ID | Attempt | Expected result |
|---|---|---|
| SEC-T01 | POST includes allow_graph_draw=true | ignored/rejected as unknown; graph remains denied |
| SEC-T02 | POST includes graph_ready=true | no effect |
| SEC-T03 | route contains graph_expression | graph removed from execution copy |
| SEC-T04 | selected subject plus graph_expression | selected subject preserved; graph denied |
| SEC-T05 | planner/orchestrator receive different route objects | test fails; implementation must use same copy |
| SEC-T06 | original route mutated during sanitization | test fails |
| SEC-T07 | model emits graph draw on graph route | draw downgraded to text |
| SEC-T08 | model emits graph draw on non-graph route | draw downgraded; no false route-request diagnostic |
| SEC-T09 | _clean_expr=None | graph denied |
| SEC-T10 | _clean_expr raises | graph denied; exception contained |
| SEC-T11 | NumPy absent | graph denied |
| SEC-T12 | SymPy absent | graph denied |
| SEC-T13 | environment sets graph enable-like variable | graph denied |
| SEC-T14 | cached AIEngine instance reused across concurrent requests | no authorization leakage; each call false |
| SEC-T15 | model returns visual_status=READY | API overwrites/does not trust model status |
| SEC-T16 | client echoes graph_capability object in request | no effect |
| SEC-T17 | arithmetic succeeds while graph requested | arithmetic result may pass; graph remains not executed |
| SEC-T18 | direct graph handler test passes | no change to public API readiness claim |
| SEC-T19 | unknown future metadata returned | client does not infer graph authorization |
| SEC-T20 | no_matching compatibility conversion | graph diagnostic remains and graph is still not executed |

## 8. API authorization boundary and future readiness

G1's authorization graph is intentionally one-way:

```text
Untrusted request
    ↓
QuestionRouter (may identify graph request)
    ↓
G1 API policy: graph_allowed = false
    ├── execution route: graph_expression removed
    │       ↓
    │   TaskPlanner → ExecutionOrchestrator
    │       ↓
    │   no graph_engine action
    └── AI lesson generation: allow_graph_draw = false
            ↓
        AIEngine._normalize
            ↓
        graph draw → text draw
```

No response status, dependency import, direct graph test or model statement can transition G1 into an authorized state.

Future G2–G5 may define readiness only after:
- graph grammar and domain analysis;
- bounded numerical computation;
- independent oracle verification;
- canonical payload schema and validation;
- renderer contract and browser tests;
- resource/security limits;
- versioned readiness receipt;
- explicit owner approval.

That future work cannot be enabled as part of G1.

## 9. Acceptance checklist

- [ ] All SEC-01–SEC-18 invariants have tests or documented out-of-scope treatment.
- [ ] SEC-T01–SEC-T20 negative tests are mapped to G1 test modules.
- [ ] Full source call-site/alternate-route inventory is complete before implementation.
- [ ] No API request field can enable graph.
- [ ] No environment flag or dependency presence can enable graph.
- [ ] No cached instance/global state can leak authorization across requests.
- [ ] Model output and response metadata cannot authorize graph.
- [ ] Public lesson API does not schedule graph_engine.
- [ ] Direct internal graph-handler availability is stated honestly.
- [ ] No source, tests, dependencies, CI, frontend, migration, worker, PR, merge or deployment changes made by this batch.

## 10. Approval boundary and next batch

This is a security review and negative-test design only. It does not authorize implementation.

**Next Batch 450 — D-01 G1 Complete Graph Call-Site Inventory, API Route Enumeration and Scope Closure.**

- Complete a pinned-tree search for graph_engine, graph_expression, AIEngine.generate_lesson, _normalize and registry execution.
- Enumerate every FastAPI route and identify any public or background path to graph execution.
- Classify each call site as public API, internal-only, test-only or unreachable.
- Close the remaining "only public lesson API" scope uncertainty before G1 approval.
- Documentation-only; no source, tests, frontend, migration, CI or deployment changes.
