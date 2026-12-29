# D-01 G1 Remaining Risk Register, Rollback Contract and Operational Monitoring Requirements — Batch 452

**Document ID:** MINDLOOM-ARCH-457  
**Research batch:** 452  
**Status:** IN_RESEARCH / DRAFT — residual-risk and operational-safety design; no implementation or deployment changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–456  
**Decision:** G1 remains READY FOR OWNER REVIEW, NOT AUTHORIZED FOR IMPLEMENTATION

---

## 1. Executive result

G1 is a safety downgrade: it removes graph execution and graph visuals from the public lesson API while preserving text lessons and unrelated calculations. Its rollback policy must therefore be asymmetric:

**Never roll back to the pre-G1 fail-open behavior.**

A future rollback target must be a previously tested G1-safe build. If no such build exists, use a forward fix or temporarily fail the affected lesson request safely; do not restore a version that accepts graph output when the validator is missing.

Operational monitoring should use the existing API response fields and bounded application logs. G1 does not require a metrics service, Redis, a paid observability product or a new dependency. Raw learner questions, graph expressions, user identifiers, tokens, provider errors and generated graph payloads must not be logged.

## 2. Residual risk register

Likelihood is qualitative and applies to the proposed G1 change, not to current production incident frequency.

| ID | Risk | Likelihood | Impact | Evidence/status | Mitigation / gate |
|---|---|---|---|---|---|
| RSK-01 | Normalizer signature change breaks positional callers | Medium | High | generate_lesson has existing optional positional parameters | append keyword-only default-false parameter; run call-site compatibility tests |
| RSK-02 | Validator missing/raising still accepts graph | Low after fix | Critical | current fail-open expression verified | callable + explicit authorization + exception-safe deny; G1-01–03 |
| RSK-03 | Graph expression remains on route sent to planner/orchestrator | Medium | Critical | both independently derive graph_engine from route | one sanitized object for both; G1-11/12 |
| RSK-04 | Non-graph route object identity changes | Medium | Medium | test_engine_lesson_context asserts original route passed through | copy only when graph_requested; identity regression |
| RSK-05 | Selected-subject override/payload is lost | Medium | High | override occurs before planner | sanitize after override; preserve subject and domain_query |
| RSK-06 | Graph-only request becomes misleading global-AI success | Medium | Medium | no_matching compatibility conversion exists | preserve handled_by_global_ai_engine plus separate graph diagnostic |
| RSK-07 | Graph status overwrites arithmetic/subject execution status | Medium | High | mixed execution can be partial | separate graph diagnostic from overall execution state |
| RSK-08 | Model emits graph on a non-graph route | Medium | High | model output is untrusted | normalizer default-deny for every lesson; no false route-request diagnostic |
| RSK-09 | Cached AIEngine instance leaks authorization across requests | Low if per-call | Critical | API _ai factory is LRU-cached | no mutable instance/global flag; per-call false |
| RSK-10 | Client or environment flag enables graph | Low if no flag | Critical | LessonRequest currently has no authorization field | no request field/environment override; negative tests |
| RSK-11 | Persisted visual_status contaminates assessment prompt | Medium | Medium | assessment route serializes entire lesson_content | project title + steps only; test prompt exclusion |
| RSK-12 | Existing JSONB lesson_content exceeds size cap | Low | Medium | 262,144-byte database constraint | status is small; preserve current limit and test realistic maximum lesson |
| RSK-13 | Guest persistence accidentally occurs | Low | High | guest access is a product requirement | assert no _sb_request calls in guest test |
| RSK-14 | New status field breaks frontend | Low | Medium | client spreads top-level and nested lesson objects | additive nested field; no UI change; E2E contract |
| RSK-15 | New test module is not collected by CI | Medium | High | prior workflow audit found collection gaps | verify exact active CI command and collected test count |
| RSK-16 | Direct internal graph handler remains callable and is misrepresented as disabled | Certain by design | Medium | registry remains registered | scope statement: public API only; separate future internal gate |
| RSK-17 | Status metadata is trusted as proof of graph correctness | Low | High | status is diagnostic only | never use status as authorization input |
| RSK-18 | Persistence error returns 503 after generation | Existing behavior | Medium | API outer handler converts exception to safe 503 | preserve; never claim saved true |
| RSK-19 | G1 text fallback silently loses teaching sequence consistency | Low | High | normalizer checks board/write equality | assert exact sequence parity after downgrade |
| RSK-20 | Emergency rollback restores fail-open behavior | Medium without policy | Critical | pre-G1 is not a safe rollback target | safe rollback invariant and release gate |

## 3. Rollback principles

### 3.1 Immutable safety invariant

For every deployed G1 version and every rollback target:

- graph authorization defaults false;
- missing/raising validator denies;
- public API never schedules graph_engine;
- unauthorized model graph draws become text;
- non-graph lesson generation remains available where possible.

A rollback that violates any of these is prohibited.

### 3.2 Safe rollback target

Before the first G1 deployment:
- retain the exact pre-deployment source artifact;
- create and test a G1-safe candidate;
- identify a previous G1-safe artifact before promoting any subsequent G1 release;
- record artifact/commit SHA and test evidence.

The pre-G1 application commit is not a safe rollback target because it contains the known fail-open normalizer and API continuation path.

### 3.3 Component-level rollback

| Failure | Safe response |
|---|---|
| G1-C assessment projection breaks assessment generation | revert/fix only the projection while retaining G1-A and G1-B graph denial |
| visual_status persistence serialization fails | stop writing the optional status or forward-fix its placement; retain route and normalizer denial |
| non-graph route behavior regresses due unnecessary copy | restore original route identity for non-graph requests; preserve conditional graph copy |
| graph-only compatibility conversion loses metadata | fix metadata attachment order; do not restore original graph route |
| AI normalizer change breaks math/text | forward-fix non-graph branch; retain graph default-deny |
| API route sanitizer has a defect | use a tested safe route gate or return a safe failure for graph requests; never call orchestrator with the original graph route |
| severe lesson API regression | temporarily return the existing safe service failure for affected requests while preserving graph denial; do not restore fail-open graph acceptance |

### 3.4 No safe prior G1 artifact

If the first G1 release is faulty and no previous G1-safe release exists:
1. do not roll back to pre-G1;
2. disable or safely fail the affected public lesson path if necessary;
3. apply a forward fix;
4. run focused and full regression tests;
5. redeploy only after explicit approval.

Do not add a hidden environment variable that switches graph back on during rollback.

## 4. Operational monitoring model

### 4.1 Signals

G1 should expose only bounded, non-sensitive outcome signals:

| Signal | Source | Purpose |
|---|---|---|
| graph_request_denied | engine_execution.graph_capability | count public graph requests safely downgraded |
| graph_execution_scheduled | test spy in CI; future internal audit | must remain zero for public lesson API |
| graph_draw_downgraded | normalizer test evidence; optional bounded server event | detect model graph attempts |
| lesson_generation_success/failure | existing lesson response/logging | detect text lesson reliability regressions |
| non_graph_execution_status | engine_execution.status | monitor arithmetic/subject execution regressions |
| visual_status_degraded_text_only | lesson.visual_status | count successful text-only graph-request lessons |
| persistence_saved | existing saved boolean | monitor authenticated persistence |
| API 4xx/5xx and latency | hosting platform/API | detect service regressions |

No new metrics backend is required for G1. If host logs cannot support a signal, record it as unavailable rather than introducing a paid dependency.

### 4.2 Safe event shape

If structured logging is approved, use fixed fields only:

```json
{
  "event": "graph_visual_request_denied",
  "policy": "g1_default_deny",
  "requested": true,
  "executed": false,
  "status": "UNAVAILABLE",
  "reason": "graph_visual_pipeline_not_ready"
}
```

Do not log:
- raw graph_expression;
- learner question/topic;
- user/student ID or email;
- bearer token or Supabase key;
- provider prompt/response;
- raw exception message or stack trace;
- graph samples, coordinates or generated lesson text.

A single fixed event should not be emitted for every non-graph request. Avoid high-cardinality labels.

### 4.3 Alert conditions

Future G1 operations should alert or trigger investigation if:
- any public API response contains draw.type=graph;
- any public API graph request reports executed=true;
- graph_engine appears in a public lesson plan after G1 sanitization;
- a graph request succeeds without graph_capability diagnostic;
- DEGRADED_TEXT_ONLY lesson contains graph geometry;
- non-graph lesson success rate materially drops after G1;
- arithmetic/subject execution failure rate rises beyond the agreed baseline;
- lesson_generation 5xx rate increases;
- authenticated save rate unexpectedly falls;
- guest requests create persistence writes.

Thresholds must be established from a measured baseline; do not invent numeric alert thresholds before observing production traffic.

## 5. Privacy and retention

- Use aggregate counts and fixed status values.
- Do not log raw questions or expressions.
- Do not log account identifiers.
- Do not persist a graph request event as a new activity event in G1.
- Do not change retention or database schema.
- If existing platform logs contain exception text, ensure graph validator exceptions are converted to fixed reason codes before logging.
- Keep provider diagnostics in the existing server-only diagnostic path; do not copy them into graph_capability.

## 6. Post-deployment verification protocol

This is a future checklist only; no deployment is authorized.

### Immediately after approved deployment
- verify /api/health remains healthy;
- verify non-graph text lesson;
- verify math/text draw normalization;
- verify graph request returns a text-only lesson and graph diagnostic;
- verify mixed graph + arithmetic still executes arithmetic;
- verify guest lesson remains non-persistent;
- verify authenticated lesson saves text-only lesson_content with visual_status;
- verify assessment generation uses title/steps only;
- verify no graph handler call is observable in API test/instrumented evidence.

### Observation window
Monitor:
- lesson generation success/failure;
- non-graph execution outcomes;
- graph request denied counts;
- saved/no-session return behavior;
- API 5xx and latency;
- guest/authenticated request split.

Do not enable graph as a follow-up to a low error rate. G1 success proves only safe text-only fallback.

## 7. Rollback drill

Before production promotion, rehearse in a non-production environment:
- roll back G1-C while keeping G1-A/G1-B;
- simulate assessment projection failure;
- simulate non-graph route identity regression;
- simulate AI validator import failure;
- verify no rollback target re-enables graph;
- verify guest/authenticated persistence boundaries;
- record exact artifact SHAs and rollback time.

No live database writes or production rollback should be used as a test.

## 8. Residual risks requiring future work

G1 does not solve:
- internal direct EngineRegistry graph execution;
- graph domain correctness;
- SymPy/NumPy resource safety;
- graph payload schema;
- independent numerical oracle;
- frontend renderer readiness;
- adaptive sampling or browser performance;
- graph accessibility;
- graph output persistence beyond text-only status;
- a versioned graph readiness receipt.

Those remain G2–G5 research and approval items.

## 9. Acceptance checklist

- [ ] All RSK-01–RSK-20 have mitigation/owner or explicit accepted limitation.
- [ ] Pre-G1 is prohibited as a rollback target.
- [ ] Component rollback preserves graph denial.
- [ ] Safe event schema contains no learner or secret data.
- [ ] No new metrics/dependency service is required for G1.
- [ ] Alert conditions are defined without invented thresholds.
- [ ] Guest/authenticated persistence and assessment prompt projection are monitored.
- [ ] Post-deployment verification is documented but not executed.
- [ ] Rollback drill is documented but not run.
- [ ] No source, tests, frontend, migration, CI, PR, merge or deployment changes made.

## 10. Approval boundary and next batch

This risk/rollback design does not authorize implementation or deployment.

**Next Batch 453 — D-01 G1 Cross-Document Consistency Audit and Final Decision Ledger.**

- Cross-check Batches 443–452 for contradictions, stale file scopes, status names and test-ID coverage.
- Reconcile exact source/test boundaries and approval status.
- Identify any remaining gaps that prevent an unambiguous owner decision.
- Publish one canonical G1 decision ledger without duplicating the detailed documents.
- Documentation-only; no source, tests, frontend, migration, CI, PR, merge or deployment changes.
