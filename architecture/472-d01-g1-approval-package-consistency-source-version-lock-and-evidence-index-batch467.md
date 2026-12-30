# D-01 G1 Approval-Package Consistency Audit, Source/Document Version Lock and Final Evidence Index — Batch 467

**Document ID:** MINDLOOM-ARCH-472  
**Research batch:** 467  
**Status:** IN_RESEARCH / DRAFT — documentation consistency audit; G1 remains PENDING OWNER APPROVAL  
**Application source baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Documentation branch at audit start:** `1b555991c3a964617adc4957f14ac2345b4be46d`  
**Parent:** Documents 443–471  
**Decision boundary:** Research/documentation permission does not authorize source, test, dependency, CI, frontend, database, PR, merge or deployment changes.

---

## 1. Executive result

The G1 owner-approval package is internally coherent enough to remain a narrow owner-review package, but it is **not an implementation authorization** and its evidence is still design-level rather than execution-level.

This audit independently rechecked:
- current `main` branch ref and source blob IDs;
- current documentation branch ref and the immediately preceding branch-head snapshot recorded in Document 471;
- the 20 G1 requirements, 15 state-machine rows, 20 traceability invariants, 20 failure injections, 18 security invariants, 20 security-negative cases and 20 backward-compatibility cases;
- canonical test-case identity and oracle definitions;
- the exact two-production/three-test-file proposed diff boundary;
- route, normalizer, persistence and assessment source locations;
- the branch-divergence no-implementation gate.

**Conclusion:** no contradiction was found that requires widening or redesigning the proposed G1 scope. Several important qualifications are made explicit below: the two compatibility cases that rely on existing browser E2E are not new frontend guarantees; test-case IDs are not test methods; fixed safety invariants (FSI) are distinct from traceability invariants (I); and the documentation branch is not a safe implementation base.

No tests were created or run. No application source was edited.

## 2. Immutable source and document version lock

### 2.1 Git refs verified at audit start

| Ref | Verified commit | Meaning |
|---|---|---|
| `main` | `9fc8cbb210a758fcd88481487e007f64ad81f6ac` | Application source baseline used by G1 evidence |
| `docs/mindloom-architecture-plan` | `1b555991c3a964617adc4957f14ac2345b4be46d` | Documentation branch head at this audit |

The main ref remains the same baseline recorded in Documents 463–471. The documentation branch head is newer than the head captured in Document 471 (`c9696cd9fc5107d7c5d75e87e6c8a206b5a88b05`). The intervening commit `1b555991c3a964617adc4957f14ac2345b4be46d` has the message `docs(architecture): record documentation branch source divergence gate`; its commit file list contains only Document 471. This is a documentation-only update, not an application-source change.

### 2.2 Current source blob revalidation

The following current-main blob IDs were re-fetched and match the values recorded in Document 471:

| Path | Current main blob | Document 471 expected blob | Result |
|---|---|---|---|
| `src/ai_engine.py` | `70a6e7adb727831abadb1bfc74843815a259e15f` | same | MATCH |
| `api/index.py` | `418c4da1f63e35c30fdbff17db2b27f409cc2ca1` | same | MATCH |
| `tests/test_lesson_graph_normalization_safety.py` | `ec259c60cec9eca83d146ad358d742d26296c3f8` | not separately pinned in Document 471 | fetched |
| `tests/test_assessment_generation_limits.py` | `b93917f6f500b6ac7bb8df122c1c7ee75c473fbc` | not separately pinned in Document 471 | fetched |

The first two are the production source files and exactly match the source baseline hashes used by the approval package. The two existing focused test files have identical blobs on `main` and the documentation branch at audit time.

The proposed new file `tests/test_api_graph_fail_closed.py` does not exist on current `main`; it remains a future, owner-approved test addition, not an existing test or evidence artifact.

### 2.3 Documentation branch is not an implementation base

The GitHub compare result for `main` and `docs/mindloom-architecture-plan` is **diverged**, with the common ancestor at `718a804fde8716289373b67d6e187ac02f135c3b` and the docs branch 91 commits behind current main. The earlier recursive tree audit recorded 32 non-architecture blob paths that differ.

Two direct source checks prove why this matters:
- docs-branch `src/ai_engine.py` blob: `3a77db24a5e464266b0c238ceb90d012ef24f27c`, different from current main;
- docs-branch `api/index.py` blob: `808cb69f474dcd10e5d2ab587dcc5e01ec721833`, different from current main.

**Release control:** G1 must never be implemented on this documentation branch. After explicit G1 approval, implementation requires a fresh branch from the then-current `main`, re-fetching the approved source/test files and rerunning the source audit if any pinned blob changed. No merge, rebase or cherry-pick of the documentation branch is authorized by this research.

## 3. Source-to-requirement location index

The following line references were rechecked against the pinned current-main blobs above. They are source locations, not proof that the proposed changes have been implemented.

| Concern | Source location | Current behavior/evidence | Proposed G1 responsibility |
|---|---|---|---|
| Normalizer declaration and graph filtering | `src/ai_engine.py:504–` | `_normalize(lesson)` has no authorization argument; it validates lesson steps and graph draw content | G1-A: add keyword-only default-deny control and fail-closed validator behavior |
| Normalizer call in model loop | `src/ai_engine.py:742` | `generate_lesson` calls `self._normalize(parsed)` without an authorization parameter | Keep public generation on the default-deny path |
| API lesson pipeline | `api/index.py:244–350` | routing, selected-subject override, level assignment, planning, execution, no-matching conversion, generation and authenticated persistence | G1-B/C: sanitize graph route, add bounded diagnostic/status and preserve persistence behavior |
| Selected-subject override | `api/index.py:253–262` | explicit UI subject overwrites automatic route subject and may replace engine payload | Derive graph request only after this override |
| Planner/orchestrator calls | `api/index.py:264–267` | same current route object is sent to planner and orchestrator | For graph requests, send the same deep-copied sanitized route to both |
| No-matching compatibility conversion | `api/index.py:272–275` | no-matching status becomes global-AI handled status | Attach graph diagnostic after conversion; do not overwrite execution status |
| Lesson generation and failure envelope | `api/index.py:276–315` | real AI generation; failed lesson returns before success result/persistence | Keep failure envelope; do not attach lesson visual status to failure |
| Success result and persistence | `api/index.py:317–350` | diagnostics removed; same lesson object placed in response and persisted for authenticated requests; session and activity writes are separate | Attach success-only status before result/persistence; preserve no-write guest path and no false saved claim |
| Public endpoint/auth/rate-limit/threadpool | `api/index.py:353–380` | auth and rate limit precede synchronous _create_lesson dispatch through worker thread | Preserve order and existing 401/429/503 boundaries |
| Assessment session and lesson read | `api/index.py:609–628` | persisted lesson_content is loaded and checked for steps | Project title/steps only before prompt serialization |
| Assessment prompt serialization | `api/index.py:647–659` | entire lesson object is serialized into the prompt (up to the existing 10,000-character bound) | Exclude visual_status and all operational metadata while preserving learner-facing step content |

A future implementation review must re-fetch line numbers from the exact implementation branch; these line references are valid only for the pinned source blobs.

## 4. Canonical case inventory and count reconciliation

Document 463 defines canonical case IDs, not a one-to-one test-method-per-requirement scheme.

| Case family | ID range | Count | Intended location |
|---|---|---:|---|
| Normalizer | NRM-001–010 | 10 | `tests/test_lesson_graph_normalization_safety.py` |
| Real AIEngine generation/retry | GEN-001–012 | 12 | `tests/test_api_graph_fail_closed.py` |
| API route/planner/orchestrator | API-001–021 | 21 | `tests/test_api_graph_fail_closed.py` |
| Persistence | PERSIST-001–008 | 8 | `tests/test_api_graph_fail_closed.py` |
| Consumer compatibility | COMPAT-001–007 | 7 | API tests and existing consumer regression |
| Concurrency/threadpool | CONC-001–006 | 6 | `tests/test_api_graph_fail_closed.py` |
| **Canonical scenarios total** |  | **64** | Includes overlapping requirement coverage; not 64 new test methods |

The three named regression references `REG-VOICE-001`, `REG-ENGINE-001` and `REG-SEQUENCE-001` are existing regression evidence, not additional G1 implementation test cases. Existing test method counts in source are inventory evidence only; they do not prove execution.

### 4.1 Oracle separation

The canonical oracle registry is O0–O9:
- O0 literal contract;
- O1 independently captured route snapshot;
- O2 real planner/orchestrator and plan validation;
- O3 real AIEngine normalizer;
- O4 captured persistence request boundary;
- O5 existing auth/rate-limit boundary;
- O6 isolated child-process import test;
- O7 worker-thread boundary observation;
- O8 request-keyed concurrency correlation;
- O9 existing consumer/browser regression.

The expected value must be independently authored for the behavior under test. Production helpers cannot generate their own expected values. An empty execution list is not a graph non-invocation proof without a registry spy. Response equality is not persistence equality without capturing the actual request body.

### 4.2 Compatibility evidence qualification

- BC-01 maps to COMPAT-001 and uses an existing browser/API consumer regression.
- BC-06 maps to COMPAT-006 and is limited to the existing E2E consumer evidence.
- These do not prove new frontend behavior. No frontend file or E2E test is inside the proposed G1 diff. A new browser guarantee requires a separate owner-approved frontend scope.
- BC-02–BC-20 remain mapped to API/compatibility/persistence or unchanged regression cases as defined in Document 463.

## 5. Requirement-family reconciliation

The exact mappings remain in Document 463. This audit checked the ranges and the case references, and makes the cross-family distinctions explicit.

| Requirement family | Declared range | Reconciliation result |
|---|---:|---|
| G1 implementation requirements | G1-01–20 | 20/20 mapped to NRM/API/PERSIST canonical cases |
| State-machine rows | SM-01–15 | 15/15 mapped to API/normalizer/persistence cases |
| Traceability invariants | I-01–20 | 20/20 mapped to canonical cases and primary oracles |
| Failure injections | FI-01–20 | 20/20 mapped; FI-04 intentionally exercises isolated optional import and normalizer default-deny |
| Security invariants | SEC-01–18 | 18/18 mapped |
| Security-negative cases | SEC-T01–20 | 20/20 explicitly mapped to canonical cases |
| Backward compatibility | BC-01–20 | 20/20 mapped; BC-01/06 retain existing-E2E-only limitation |
| Fixed safety invariants | FSI-01–20 | 20/20 stated in Document 471; crosswalk below distinguishes them from I-01–20 |

### 5.1 FSI-to-traceability crosswalk

FSI and I are separate namespaces. FSI are release conditions; I are test-traceability invariants. They must not be renumbered or treated as identical.

| Fixed safety invariant | Closest traceability invariant(s) | Additional canonical evidence |
|---|---|---|
| FSI-01 public graph execution denied | I-01, I-08 | API-001/004/005; registry spy |
| FSI-02 normalizer default-deny | I-01, I-02 | NRM-001–005 |
| FSI-03 validator required for internal positive branch | I-02 | NRM-001–003; internal-only positive branch |
| FSI-04 optional dependency failure denies | I-02 | NRM-009; child-process oracle O6 |
| FSI-05 model output is not authorization | I-18 | API-003/016/017 |
| FSI-06 request/environment is not authorization | I-19, I-20 | API-017; SEC-T01/02/13/16 |
| FSI-07 route decision derived once after overrides | I-17 | API-001/002/015; route snapshot O1 |
| FSI-08 graph route isolated by deep copy | I-04, I-06 | API-002/011; nested mutation assertions |
| FSI-09 planner/orchestrator receive same route | I-06, I-07 | API-002; object-identity oracle O1 |
| FSI-10 nested payload isolation | I-04 | API-011; deep nested snapshot |
| FSI-11 non-graph capability preserved | I-03, I-09 | NRM-006–008; API-005/015 |
| FSI-12 diagnostic bounded and separate | I-10, I-12 | API-003/012; literal O0 |
| FSI-13 execution status not overwritten | I-11 | API-007/013; literal status oracle |
| FSI-14 lesson status success-only | I-12, I-13 | API-003/014 |
| FSI-15 persisted/returned lesson identical | I-15 | PERSIST-001; captured request body O4 |
| FSI-16 guest no-write | I-14 | PERSIST-002/006 |
| FSI-17 no false saved claim | I-16 | PERSIST-003/004 |
| FSI-18 assessment metadata isolation | no one-to-one I ID | assessment projection assertion; BC-16 and prompt-capture evidence |
| FSI-19 existing top-level API contract preserved | I-10/I-11 plus BC-01–17 | API response compatibility cases; no new top-level key |
| FSI-20 no unsafe rollback | no direct request-time I ID | RSK-rollback gate and post-implementation rollback review |

No forced one-to-one mapping is asserted where the original traceability model does not define one. FSI-18 and FSI-20 require explicit release-gate evidence beyond the request-time I-01–20 set.

## 6. Scope and implementation boundary audit

The five-file proposed change boundary is consistent across Documents 458, 467, 468 and 471:

**Production (2):**
1. `src/ai_engine.py` — default-deny normalization and validator failure handling.
2. `api/index.py` — deep route copy, fixed diagnostic/status placement, persistence identity and assessment title/steps projection.

**Tests (3):**
1. `tests/test_lesson_graph_normalization_safety.py` — G1-A normalizer contract.
2. `tests/test_api_graph_fail_closed.py` — new G1-B/C API, real generation, route, retry, persistence and concurrency harness.
3. `tests/test_assessment_generation_limits.py` — assessment prompt projection assertion.

Regression-only files listed in Document 471 remain unchanged. In particular, `tests/test_engine_lesson_context.py` is retained as non-graph route-identity evidence, not an edit target.

No additional source file, frontend file, workflow, dependency, schema, migration, RLS/grant, activity-event metadata or database transaction is included.

## 7. Safety semantics that must remain explicit

1. **Public denial vs internal diagnostic:** G1 blocks graph execution through the public lesson API. It does not remove the internal graph handler from EngineRegistry or prove every internal call path is disabled.
2. **Internal normalizer positive branch:** `allow_graph_draw=True` is permitted only for explicitly controlled internal/test calls with a callable validator returning a non-empty string. Public `generate_lesson` has no authorization argument and its normalizer call must retain the default false value. This is not a public security control surface.
3. **Route identity:** non-graph requests continue to pass the original route object. Graph-request execution uses one deep copy with only `graph_expression` removed; the original nested payload remains unchanged.
4. **Status separation:** graph diagnostic is a fixed, nested diagnostic. It never becomes execution success and never overwrites planner/orchestrator status. `lesson.visual_status` exists only after successful normalized lesson generation.
5. **Persistence:** the authenticated path has two independent PostgREST writes. A session may be committed before an activity-event write fails. G1 does not promise transaction rollback or idempotency.
6. **Assessment:** the prompt receives only the lesson's learner-facing title and steps. It must not receive `visual_status`, graph diagnostic, provider diagnostics or unknown operational fields.
7. **Compatibility:** no frontend status banner or graph renderer is delivered by G1.

## 8. Evidence gaps and release gates

| Gap | Why it remains open | Required evidence before release |
|---|---|---|
| No implementation diff | Owner approval pending | approved G1-A/B/C diffs within exact five files |
| No tests executed | Current work is design/research | baseline and post-change unittest receipts |
| No test collection proof for new API file | file does not yet exist | unittest discovery count and collected test IDs |
| No runtime optional-import result | NRM-009 is only designed | isolated subprocess execution receipt |
| No concurrency capacity proof | O7/O8 verify test isolation, not production load | separate measured capacity/timeout study |
| Browser future-enum handling limited | BC-01/06 use existing E2E | separate frontend scope if a new UI guarantee is required |
| Partial-write behavior remains | two independent PostgREST writes | no false saved claim; transactional/idempotency work is separate |
| Docs branch divergence | production blobs differ from main | fresh implementation branch from then-current main |
| Prompt sequence mismatch | base prompt says exactly one; correction prompt says 1–3; normalizer permits 1–4 | preserve current behavior; owner decision and separate prompt contract change |
| Production traffic baseline absent | no measured rollout baseline | separate operational review before any deploy |

**No release status may be inferred from this document.** A design matrix is not a test result, and a source audit is not a runtime proof.

## 9. Final evidence index

| Evidence | Document |
|---|---|
| Original G1 requirements and source-change scope | 448 |
| Test dependency/isolation and CI impact | 449 |
| Route-copy, response and persistence compatibility | 450 |
| Consumer inventory and BC cases | 451 |
| Response state machine and transition rules | 452 |
| I/FI/security/BC oracle crosswalk | 453 |
| Security trust boundary | 454 |
| Complete graph call-site and API route inventory | 455 |
| Implementation readiness and exact diff | 456 |
| Risk, rollback and monitoring | 457 |
| Cross-document decision ledger | 458 |
| CI collection command audit | 459 |
| Dependency-tier matrix | 460 |
| Fixture and real AIEngine/API harness design | 461 |
| Retry/failure and threadpool isolation | 462 |
| Canonical case IDs and O0–O9 oracles | 463 |
| Golden lesson fixture and digest | 464 |
| Patch topology and cleanup | 465 |
| Source-to-test call graph and hidden bypass | 466 |
| Exact source diff and status placement | 467 |
| Adversarial source diff and error precedence | 468 |
| Function-level patch pseudocode | 469 |
| Threat model and negative-control completeness | 470 |
| Owner approval, fixed invariants and decision register | 471 |

The canonical lesson golden in Document 464 uses Python JSON serialization with explicit options and SHA-256 `7bc9f963fd23cd3f531aed157835a244163911b8f4f176395bf5a8b048a66475`. It is not an RFC 8785/JCS digest. Any future fixture execution must recompute the digest from the literal fixture and fail on mismatch; do not update the expected digest merely to make a test pass.

## 10. Decision and next batch

**G1 state:** READY FOR OWNER REVIEW; PENDING OWNER APPROVAL; NOT AUTHORIZED FOR IMPLEMENTATION.

The owner-approval request remains limited to G1-A, G1-B and G1-C as separately reviewed batches, within the exact two-production/three-test-file boundary. Approval of those stages would not approve merge, deployment, frontend work, graph rendering, schema migration or unrelated MindLoom architecture work.

**Next Batch 468 — D-01 G1 Owner-Approval Decision Semantics, Approval Evidence and Implementation-Branch Handoff Gate.**

- Define what constitutes explicit owner approval for G1-A/B/C and how approval scope is recorded without inferring it from general research permission.
- Specify partial approval, rejection, expiration and source-baseline drift handling.
- Define the exact fresh implementation-branch handoff from current main and preflight evidence.
- Separate approval of code edits from approval of tests, dependency/CI changes, merge and deployment.
- Documentation-only; no source, tests, dependencies, CI, branch merge/rebase or deployment changes.
