# MindLoom — Policy Authorization, Runtime Admission & Claim-Level Lesson Release Review

**Document ID:** MINDLOOM-EXEC-REVIEW-003  
**Batch:** 2 — Global Core Execution Architecture (focused deep review)  
**Version:** 0.2  
**Status:** IN_RESEARCH / DRAFT — source-grounded review; not implementation approval  
**Parent:** 02-global-core-execution-architecture.md  
**Change type:** Documentation only. No application code, database, secrets, tests, merge or deployment changed.

---

## 0. Executive conclusion

The current source has useful foundations, but the three reviewed controls are not yet a closed, enforceable end-to-end system.

1. **Policy authorization:** Supabase identity validation and user-scoped database requests exist on the lesson path. Those are not equivalent to an authorization decision for each capability, resource or side effect. The inspected ExecutionOrchestrator has no policy decision/receipt input. The route and plan are consistency-checked, not permission-checked.
2. **Runtime admission:** capability declarations explicitly state that resource profiles are unmeasured and timeout policy is not enforced. The shared EngineRegistry calls handlers synchronously in-process; subject execution calls GlobalCore directly. There is no visible per-action deadline, cancellation, aggregate resource budget, bounded worker admission or hard isolation in this path.
3. **Claim-level lesson release:** output validation is explicitly not independent truth verification. EvidenceVerifier performs URL allow-list, content hash, age metadata and lexical overlap checks only. The inspected /api/lesson path generates and returns a lesson after a minimum three-step shape check; no claim-level verification gate is visible between generation and release.

**Important distinction:** these are source observations on branch `docs/mindloom-architecture-plan`, not proof about the currently deployed Render service. Follow-up inspection has now covered the relevant learner-data, assessment, voice-job and rate-limit migrations plus the principal API service-role call sites. This improves the source-level picture, but does not prove the live database's effective policies, grants, migration state or production environment configuration.

## 1. Evidence ledger

Repository: `boni321th-cyber/MindLoom-user`  
Branch: `docs/mindloom-architecture-plan`

| Source | Inspected blob SHA | Relevant location | What it establishes |
|---|---|---|---|
| `api/index.py` | `808cb69f474dcd10e5d2ab587dcc5e01ec721833` | 145–155, 244–352, 354 onward | Supabase Auth user lookup, lesson generation path, token/no-token guest split, user-token persistence |
| `src/api_rate_limit.py` | `0bcbeec1a4238a99872aa4a886065e03fe6c8055` | rate_limit_mode, lesson_limits, client_ip, bucket helpers | Default rate-limit mode is enforce; optional fail_open/off modes exist; guest IP and user buckets |
| `src/engines/execution_orchestrator.py` | `3a0463ab8c79d04616d205c5a1acbc8ff4bb1124` | 13–150 | Plan/route/catalogue consistency checks; synchronous registry and GlobalCore calls; no policy receipt or resource envelope |
| `src/engines/engine_registry.py` | `92ffa773d1ffc447bb87d98f334a791b5337991c` | 16–121 | Handler metadata contains names/field lists; execution is direct handler invocation; exceptions return truncated raw message |
| `src/engines/global_core.py` | `9837baf2bacd2a62941dbc33e211a4149b9768c4` | 105–184 | Lazy engine factory/cache; direct engine.execute call; no runtime admission parameter |
| `src/engines/capability_catalog.py` | `ade0ad4976e0719bdecc443a36ebc47c4e3078ac` | 16–154 | Subject/shared declarations; fields not typed; resource profile unmeasured; timeout not enforced; declarations_only |
| `src/engines/output_validator.py` | `8801dbb55406bb51b5f92f52933346db778960a6` | 45–213 | Structural checks and selected deterministic recomputation; explicitly no independent truth verification |
| `src/engines/evidence_verifier.py` | `2ee081d6989453f33ae6fde5ae20791f916e2d44` | 22–59 | URL host allow-list, content hash, caller-provided age and lexical overlap; no factual entailment proof |
| `src/engines/response_contract.py` | `fa51287d18982a70a72bdbc2f3c1a789729036ab` | 1–102 | Typed block shape and limits; returned verification string says no independent factual verification is claimed |

These hashes identify the exact source snapshots reviewed. Re-audit if any source blob changes before implementation.

## 2. Review A — Policy Authorization

### 2.1 Separate the security concepts

MindLoom needs distinct checks for distinct questions:

| Concept | Question | Current evidence |
|---|---|---|
| Authentication | Who is making this request? | Supabase Auth lookup in API for a supplied bearer token |
| Product access | May this user use the lesson endpoint? | Guest route is intentionally public; signed-in path is accepted after token validation |
| Capability authorization | May this principal invoke this capability with these inputs and scopes? | No explicit authorization receipt or policy check in inspected orchestrator |
| Resource authorization | May this operation read/write this learner's data or a shared resource? | Lesson persistence uses the user's token; actual database policies were not inspected |
| Human approval | Does this action require a separate person to approve it? | No general approval workflow shown in this execution path |
| System permission | What can the process itself access? | Service-role key is used in server-side rate-limit and other service operations; secret must remain server-side |

A valid JWT is evidence of identity, not blanket permission to execute every registered capability. A capability being in a manifest or plan is not permission. A client-selected subject is not permission. A manifest hash is not permission.

### 2.2 What the current lesson path does

Observed:
- With no Authorization header, POST /api/lesson takes the guest path.
- When an Authorization header is supplied, _authenticated_user validates the bearer token against Supabase Auth. Invalid supplied credentials raise an error; they are not silently downgraded to guest.
- Rate limiting runs before lesson generation. Authenticated requests use a user-derived bucket; guests use a client-IP-derived bucket.
- _create_lesson performs routing, planning, execution and lesson generation.
- When token and user are present, lesson session and activity writes use the user's access token, rather than the service-role path.
- Guest requests do not enter the authenticated lesson-persistence branch.

Preserve these behaviors. A future policy layer must not turn public guest lesson generation into an accidental sign-in requirement, and must not let an invalid supplied token become anonymous access.

### 2.3 Critical gaps and bypass surfaces

**A1 — No capability-level policy decision in the execution path (high).**  
ExecutionOrchestrator validates the plan against the route and current catalogue. It does not receive a principal, tenant, purpose, consent context, policy version or authorization receipt. It then calls registry handlers and GlobalCore. A malicious or buggy internal caller that can construct a route and plan may reach the same execution method without proving the intended policy decision.

**A2 — GlobalCore is a direct alternate execution surface (high).**  
GlobalCore.route(subject, capability, payload) validates subject existence and payload is a dict, then invokes engine.execute. It has no principal, authorization, action scope, deadline or cancellation argument. Any future policy boundary only in the API or orchestrator would be bypassable if another caller uses GlobalCore directly.

**A3 — Plan consistency is not authority (high).**  
The plan hash binds a declaration snapshot. It does not prove that the requester may use the capability, that the capability is safe for this data, that consent is current, or that a side effect is allowed. Rechecking a hash cannot replace an authorization decision.

**A4 — Service-role blast radius must be explicit (high).**  
The API's _sb_request(service=True) path uses the Supabase service/secret key. This is appropriate for narrowly scoped server administration such as shared rate-limit RPCs, but service-role access bypasses RLS when no user JWT is supplied. Each use must have a fixed server-owned purpose, constrained SQL/RPC surface, no client-controlled table/function name, and audit coverage. Do not use service role as a general convenience for learner-owned writes.

**A5 — Rate-limit availability modes can weaken abuse protection (medium/high).**  
The helper defaults to `enforce`, which fails closed when the shared store fails. Explicit `fail_open` and `off` modes exist. Production configuration must be inspected and validated; an accidental environment value could permit unlimited lesson calls during a Supabase rate-limit outage. Do not silently switch modes at runtime.

**A6 — Trusting forwarded client IP requires deployment alignment (medium).**  
The helper trusts a configurable number of proxy hops and uses the corresponding X-Forwarded-For entry. The hop count must match the actual Render/proxy chain. Incorrect trust configuration can group unrelated users or let clients influence guest rate-limit identity. The IP hash reduces raw IP storage but is not an authentication mechanism.

**A7 — No proof of RLS policy correctness in this review (open/high).**  
The Python lesson write passes the user's JWT, which is the correct direction for RLS enforcement. But the actual migration grants, RLS enablement, SELECT/INSERT/UPDATE/DELETE policies, RPC security-definer functions, and policy tests were not inspected. Therefore do not claim that all learner tables are tenant-safe yet.

**A8 — Authorization at entry only is insufficient for delayed work (medium/high).**  
If future capability execution becomes queued or long-running, the worker must receive a narrow, expiring authorization context and re-check revocation/expiry before sensitive side effects. A request-time check alone may become stale before a delayed job runs.

### 2.4 Target authorization architecture

Use a small, explicit Policy Decision Point (PDP) and Policy Enforcement Points (PEPs). These are responsibilities inside the existing Governance Control Plane and Runtime, not new top-level architecture components.

**PDP inputs**
- Server-derived principal: guest, authenticated user, service identity or approved human reviewer.
- Tenant and ownership context derived from trusted server/database state.
- Requested operation and exact capability ID/version.
- Resource references and data classification.
- Purpose and consent references, where applicable.
- Risk class, side-effect class and environment.
- Plan/action hash, manifest hash and policy version.
- Current time, expiry and revocation state.

**PDP decision**
- `ALLOW`
- `DENY`
- `REQUIRE_CLARIFICATION`
- `REQUIRE_HUMAN_APPROVAL`
- `ALLOW_DEGRADED` only for explicitly enumerated safe read-only paths.

**Authorization receipt**
- Server-minted, integrity-protected, short-lived.
- Bound to one principal, tenant, plan/action, capability version, resource scope, operation set and policy version.
- Contains issue/expiry and revocation identifiers.
- Cannot be widened by the model, planner, subject engine or caller.
- Not accepted from client input.
- Does not contain bearer secrets or raw access tokens.

**PEP enforcement points**
1. API boundary: identity, endpoint access, request size, guest/authenticated rules.
2. Runtime admission: capability, action, scope, risk, budget and receipt validation.
3. Resource boundary: database/file/network side effects re-check scope and idempotency.
4. Persistence boundary: learner ownership, tenant and consent checks under database policy.
5. Worker boundary: revalidate expiry/revocation before delayed side effects.

### 2.5 Who approves what?

Do not make a human approval click necessary for every educational computation. That would create friction without improving safety.

| Operation class | Approval model |
|---|---|
| Guest conceptual explanation | Public product policy; no account approval; no persistence |
| Authenticated lesson generation | Valid identity plus product policy; learner-owned persistence only |
| Pure deterministic calculation | Runtime policy allow-list; bounded inputs; no extra human approval |
| Read of learner's own history | Authenticated principal plus DB/RLS ownership policy |
| Read/write shared classroom or another learner's data | Explicit membership/role and resource-level authorization |
| External network fetch | Host allow-list, purpose, data-egress policy and request budget |
| Upload ingestion or durable knowledge publication | Ownership, content scanning, quota; publication/reviewer approval only if shared/public |
| Install package, change runtime config, access secrets, alter database policy | Not available to lesson agent; operator/deployment approval |
| Delete/export/share another user's data or irreversible external action | Explicit human confirmation and narrowly scoped authorization |

For ordinary student learning, the student may choose a subject, language, level or practice action. That is product consent/preference, not administrative authorization.

### 2.6 Authorization invariants

- No capability executes unless its PEP validates the server-minted decision.
- Authorization is bound to exact action and resource; no wildcard scope by default.
- Guest identity cannot access learner profiles or durable learner state.
- Invalid supplied credentials remain an error, not guest fallback.
- Subject selection never expands data or execution permissions.
- No engine may access Supabase service-role credentials.
- A service-role function must be narrow, server-selected and separately audited.
- Deny on policy service failure for protected operations; safe public conceptual generation may continue only through a separately defined public route.
- Re-check at side-effect boundaries and after queued delay.
- Human approval must be independent of the model that proposed the action.
- Authorization decisions and denials are logged without raw tokens or sensitive learner content.

### 2.7 Required authorization tests

1. Guest lesson succeeds without persistence.
2. Invalid Authorization header fails and does not become guest.
3. Authenticated user can save only their own lesson session.
4. User A cannot read/update/delete User B's session, progress or assessment rows.
5. An authenticated user cannot access another tenant's classroom or knowledge source without membership.
6. A valid receipt for capability X cannot authorize capability Y.
7. A receipt for read cannot authorize write.
8. Expired/revoked receipt is rejected at execution and at side-effect boundary.
9. Altered plan/action hash invalidates the receipt.
10. Direct GlobalCore/registry calls cannot bypass PEP.
11. Service-role endpoints cannot accept client-controlled arbitrary table/RPC identifiers.
12. Rate-limit store outage under production `enforce` mode fails closed; no silent fallback.
13. Proxy-hop configuration tests spoofed X-Forwarded-For cases.
14. Human approval cannot be self-issued by model/engine identity.

---

## 3. Review B — Runtime Admission and Resource Isolation

### 3.1 Current implementation evidence

- Capability catalogue declares `current_target: in_process`, `resource_profile: unmeasured` and `timeout_policy: not_enforced`.
- EngineRegistry checks that a capability exists, subject scope is compatible, payload is a dictionary and required field names exist. It invokes `capability.handler(payload)` synchronously.
- EngineRegistry catches an exception but returns a truncated exception message as an error field.
- ExecutionOrchestrator loops over shared candidates synchronously and invokes GlobalCore for a subject capability.
- GlobalCore lazily constructs and caches subject engines, then directly calls `engine.execute(capability, payload)`.
- No deadline, cancellation token, concurrency slot, aggregate resource budget, worker lease or hard execution limit is passed through these calls.
- A field-name list is not a typed schema. It cannot enforce numeric ranges, units, nested structures, string lengths or semantic preconditions.

### 3.2 Threats and failure modes

**R1 — Unbounded CPU work blocks request workers (high).**  
A handler that performs expensive symbolic algebra, graph sampling, simulation or parsing can consume a web worker for an unbounded period. An HTTP timeout does not necessarily stop the Python function already running.

**R2 — Thread timeout is not hard cancellation (high).**  
A future timeout, thread join timeout or `asyncio.wait_for` cancellation does not forcibly terminate arbitrary Python/native work. The request may return while the thread/native call continues consuming CPU, memory or network resources.

**R3 — Native extension crash or memory growth (high).**  
Scientific libraries may allocate large native buffers, invoke BLAS/OpenMP threads, or crash the process. Python-level exception handling cannot contain a segmentation fault or reliably reclaim all native resources.

**R4 — Concurrency multiplication (high).**  
Per-request parallelism multiplied by web-worker count can exceed CPU/memory budgets. A per-engine limit alone is insufficient; admission must be global per process/service and must account for provider and native thread pools.

**R5 — Unbounded queue / task creation (high).**  
Adding async work without a bounded queue and backpressure moves overload from request time to memory growth. Queue capacity, worker concurrency, expiry, retries and dead-letter handling must be explicit.

**R6 — Dependency readiness is not execution permission (medium/high).**  
A package being installed or importable does not establish that a capability is safe, correctly integrated, licensed, or independently verified. Do not install dependencies during learner requests.

**R7 — Input schema is too weak (high).**  
Required field presence does not enforce type, units, magnitude, array dimensions, nesting depth, text length, file size or algorithmic complexity. An input can be syntactically valid but computationally explosive.

**R8 — Output/exception leakage (medium).**  
Registry execution returns a truncated exception string. The lesson response includes engine_execution. Exception text may disclose paths, implementation details, package names or upstream information. Public errors should be stable typed codes; detailed diagnostics belong in protected logs.

**R9 — Lazy loading does not imply safe resource usage (medium).**  
Lazy loading protects startup and avoids loading all 25 engines, but the selected engine can still allocate excessive resources or hold locks for a long time.

### 3.3 Target runtime admission pipeline

The runtime must reject work before invoking a handler when any admission condition fails.

1. **Resolve trusted capability** — exact scope-qualified ID, immutable version and handler identity from the trusted release manifest.
2. **Validate authorization** — receipt matches principal, tenant, plan/action, resource and operation.
3. **Validate typed input** — schema, units, ranges, size, nesting, collection dimensions and domain preconditions.
4. **Check readiness** — dependency and native runtime available; no request-time install/download.
5. **Classify execution** — bounded pure computation, external I/O, native/CPU-heavy or long-running job.
6. **Reserve capacity** — bounded global and per-capability concurrency; reject or queue with explicit backpressure.
7. **Reserve budget** — remaining wall-clock, CPU, memory, tokens, external calls, output bytes and retry allowance.
8. **Create cancellation/idempotency context** — operation ID, deadline, cancellation signal and side-effect idempotency key.
9. **Execute in approved isolation class** — in-process only for trusted bounded handlers; separate process/worker for hard resource containment.
10. **Validate completion** — output schema, resource measurements, deadline, authorization freshness and cancellation state.
11. **Release capacity** — cleanup locks, temporary files and reservations even on exception/cancellation.

### 3.4 Execution classes

| Class | Examples | Initial placement | Required controls |
|---|---|---|---|
| A — tiny deterministic | bounded arithmetic, unit conversion, small parsing | In-process | strict input schema, operation-count cap, deadline, finite output |
| B — moderate deterministic | small symbolic algebra, limited graph generation, statistical calculation | In-process only after benchmark | per-capability complexity caps, global concurrency, bounded arrays/output, measured runtime |
| C — native or CPU-heavy | chemistry descriptors, large matrices, ODE/PDE, 3D mesh, simulation | Isolated process/worker | OS-enforced CPU/memory/time, process kill, bounded IPC, no secrets, restricted filesystem/network |
| D — external I/O | reference lookup, approved API calls, document retrieval | Dedicated bounded I/O adapter | host allow-list, connect/read timeout, response-size cap, redirect/DNS protections, retries and egress policy |
| E — long-running or durable | large simulations, audio/video, bulk ingestion | Durable job/worker only when justified | bounded durable queue, lease, expiry, cancellation, idempotency, status polling, dead-letter policy |

Do not move every handler to a separate service. That would add cost and operational complexity. Start with the smallest class that can be proven safe; upgrade an individual capability when measurement or threat model requires it.

### 3.5 Hard versus cooperative limits

**Cooperative controls**
- Deadline object checked between algorithm phases.
- Cancellation token checked at safe checkpoints.
- Bounded loops, recursion, iterations and output cardinality.
- Provider timeout and retry budget.
- Semaphore/worker admission.

**Hard controls**
- Separate process/container/OS sandbox with CPU and memory ceilings.
- Parent supervisor terminates process after deadline.
- Filesystem allowlist and temporary working directory.
- Network disabled by default; narrowly allow-listed egress when required.
- Process count, file descriptors, output bytes and IPC payload limits.
- Native thread pool limits to avoid oversubscription.

Cooperative controls are useful but cannot contain a non-cooperative native call. A thread timeout must never be documented as a hard CPU or memory limit.

### 3.6 Budget model

Each request receives a monotonic budget envelope. Stage-level allocations are ceilings, not new independent allowances.

Fields:
- `deadline_at` and remaining wall-clock time;
- provider call count, timeout and retry budget;
- model token input/output budget;
- maximum DAG actions and depth;
- per-capability and total concurrency slots;
- CPU time and memory ceiling where the execution class can enforce them;
- maximum input, IPC and output bytes;
- external host/call/response-byte budget;
- persistence operations and transaction time budget.

Every retry consumes the original remaining budget. A retry cannot reset the deadline or increase its own privilege. Numeric values must come from benchmark and deployment measurements; no arbitrary universal values are approved in this document.

### 3.7 Admission, backpressure and fairness

- Use bounded queues only for work that must outlive the request.
- If capacity is exhausted, reject quickly with `capacity_exhausted` or return a queued job only when durable queueing is configured.
- No unbounded in-memory list of pending tasks.
- Enforce per-capability concurrency plus a service-wide cap.
- Add per-user/guest quotas to prevent one learner consuming all worker slots.
- Keep guest quotas separate from authenticated quotas; never use client-provided user IDs.
- Reserve headroom for health checks and short interactive lessons.
- Use weighted fairness only when measurements demonstrate starvation; do not add a complex scheduler prematurely.
- Circuit-break a failing external provider/capability to avoid retry storms.
- Expose queue wait time separately from execution time.

### 3.8 Dependency and supply-chain rules

- Dependency versions are pinned and reviewed at build time.
- Runtime only loads a dependency that the capability manifest declares.
- No `pip install`, arbitrary download or plugin discovery from a learner request.
- Optional scientific packages stay lazy.
- Verify package provenance, license, vulnerability status and platform compatibility before adding.
- Capability readiness must include import/runtime smoke test and a real representative execution test.
- A package being installed is not proof the capability is production-ready.
- Never expose service-role keys, provider keys or filesystem paths to child processes unless a specific, minimal secret is necessary; prefer a brokered API.

### 3.9 Runtime result contract

Every execution returns:
- operation/request/action IDs;
- capability ID, code version and isolation class;
- state: completed, failed, rejected, timed_out, cancelled, worker_lost or partial;
- stable public error code and protected diagnostic reference;
- start/end/queue timestamps and resource measurements;
- input/output schema versions and digests;
- authorization receipt reference (not the token);
- idempotency and side-effect receipt;
- warnings, assumptions, units and provenance;
- verification status set only by the verification subsystem.

Never return raw exception strings to learner-facing output.

### 3.10 Required runtime tests and experiments

1. Tiny valid input completes within measured budget.
2. Oversized input is rejected before handler invocation.
3. Invalid type, unit, dimension, nesting and non-finite input are rejected.
4. Pathological symbolic/graph input hits deterministic complexity cap.
5. CPU-heavy child process is terminated at hard deadline.
6. Memory-heavy child process is contained without killing API worker.
7. Native crash does not crash API service.
8. Cancellation prevents downstream DAG actions and rejects late worker results.
9. Saturation produces bounded queue/rejection, not memory growth.
10. Concurrent users cannot exceed service-wide worker budget.
11. Per-user quota prevents one tenant monopolizing execution.
12. Retry storm is bounded by request-wide deadline and provider budget.
13. Worker restart/replay does not duplicate side effects.
14. No request-time package install/network download occurs.
15. Exceptions do not leak sensitive details to the learner.
16. GlobalCore and EngineRegistry direct calls are covered by the same admission boundary.
17. Benchmark CPU, RSS, latency and concurrency for each capability before assigning its execution class.

---

## 4. Review C — Claim-Level Lesson Verification and Release

### 4.1 Current path and precise meaning

Observed:
- EngineOutputValidator performs bounded structural checks and selected deterministic recomputation.
- It explicitly returns `independent_truth_verification: false`.
- For some results it returns `ready_with_checks`; for other structurally safe results it returns `needs_review`.
- Both statuses currently set `display_allowed: true`.
- EvidenceVerifier allows only a small URL host list, verifies a supplied content hash, checks caller-supplied age and computes lexical token overlap.
- EvidenceVerifier explicitly states that this is not independent proof of truth.
- The inspected lesson API calls AIEngine.generate_lesson with formatted execution context, then checks that the result is a dictionary with at least three steps.
- No visible EvidenceVerifier call, claim ledger, or verification-based release gate follows generation in this API path.
- response_contract.py returns a verification string explicitly saying independent factual verification is not claimed; its integration into this lesson endpoint is not established.

**Consequence:** successful handler execution, structural validation, source integrity, lesson shape and lesson release are currently distinct. They must not be collapsed into one boolean `ok`.

### 4.2 Why whole-lesson scoring is insufficient

A lesson can contain:
- correct claims supported by evidence;
- correct but unsupported background claims;
- wrong numbers or units;
- true statements applied to the wrong jurisdiction, time or population;
- false causal explanations;
- unsupported quotations or citations;
- illustrative examples mistakenly presented as facts;
- simplifications that become misleading;
- contradictions between steps;
- claims added by the generator that were absent from tool output.

A source that contains similar words does not entail a claim. A hash proves content identity, not truth. A trusted domain can host outdated or contextually irrelevant material. A model confidence score is not an oracle. A single lesson-level score can hide one dangerous false claim among many correct sentences.

### 4.3 Claim ledger

The target pipeline must create a structured claim ledger before release.

Each claim record:
- stable `claim_id` and lesson segment ID;
- exact sentence/span in the final lesson;
- normalized proposition (without changing meaning);
- claim class;
- domain, subject and topic context;
- time, geography/jurisdiction, population and unit scope where relevant;
- origin: user premise, deterministic engine, external source, model synthesis, illustrative example or pedagogical analogy;
- evidence references and exact source spans;
- verifier/oracle selected and version;
- verification status and limitation;
- risk/severity and required release policy.

**Claim classes**
1. Deterministic result — arithmetic, algebraic result, unit conversion, computed statistic.
2. Empirical fact — science, geography, history, economics, health data.
3. Definition/taxonomy — terminology and conceptual classification.
4. Causal/explanatory claim — why/how an event or phenomenon occurs.
5. Normative/legal claim — what should happen, legal status or obligation.
6. Time-sensitive claim — current date, policy, price, election, weather or evolving research.
7. User-provided premise — a claim repeated from the learner; not silently endorsed as fact.
8. Illustrative example — invented numbers/scenario, clearly labelled as an example.
9. Analogy/metaphor — pedagogical explanation, not literal evidence.

Not every pedagogical sentence needs external citation. But every material factual proposition must be traceable to its appropriate validation path, and analogies/examples must not be confused with empirical claims.

### 4.4 Independent verification strategy by claim type

| Claim type | Preferred verification | Limits |
|---|---|---|
| Arithmetic/algebra | Independent symbolic/numeric oracle or a separately implemented checker using original inputs | Shared code and shared assumptions can correlate failures |
| Numerical/statistical result | Independent library/oracle, known invariants, tolerance and unit checks | Floating-point tolerances and assumptions must be explicit |
| Physics/engineering calculation | Dimensional analysis, independent formula recomputation, boundary/property checks | Correct arithmetic does not validate model assumptions |
| Chemistry/biology | Validated domain package/reference database and source evidence | Version, species/organism, conditions and provenance matter |
| History/geography/economics | Multiple credible sources, temporal/geographic scope and contradiction review | Source agreement is not always truth; contested interpretations must remain visible |
| Law/policy | Jurisdiction-specific primary source, effective date and exact provision | General summaries cannot substitute for current law |
| Health/sports science | Authoritative clinical/public-health evidence and risk-specific policy | High-impact claims need conservative release and qualified limitations |
| Language/arts/music | Corpus/rule/reference checks where meaningful plus expert/learner evaluation | Many outputs are interpretive; do not invent a false binary truth score |
| Current facts | Fresh authoritative source and timestamp | Stale source cannot be upgraded by lexical overlap |

Independence must be documented. Calling two libraries that share the same underlying implementation or dataset is not necessarily independent verification.

### 4.5 Evidence model

An evidence item must include:
- canonical URL or internal artifact reference;
- publisher/organization and source type;
- title and author/maintainer when available;
- publication and last-updated dates derived from the source, not supplied only by the model;
- retrieval timestamp;
- exact excerpt/span and content digest;
- jurisdiction, geographic, temporal and population scope;
- source authority/reliability rationale;
- version or dataset release;
- known conflicts and limitations.

The evidence subsystem must distinguish:
- source integrity;
- source freshness;
- source authority;
- claim relevance;
- entailment/support;
- contradiction;
- coverage/completeness.

A valid content hash establishes that the retrieved content matches the hashed content. It does not establish that the publisher is correct or the claim follows from the source.

### 4.6 Verification states

Per claim:
- `SUPPORTED_IN_SCOPE`
- `CONTRADICTED`
- `INSUFFICIENT_EVIDENCE`
- `SOURCE_CONFLICT`
- `STALE`
- `SCOPE_MISMATCH`
- `ORACLE_DISAGREEMENT`
- `NOT_ASSESSED`
- `NOT_APPLICABLE`

Per lesson:
- `VERIFIED_WITHIN_SCOPE` — every material claim meets its policy threshold; scope and limitations are shown.
- `PARTIALLY_VERIFIED` — some material claims are supported; unsupported parts are removed, qualified or visibly separated.
- `SOURCE_SUPPORTED_NOT_INDEPENDENTLY_VERIFIED` — evidence is relevant, but no independent oracle/entailment check was completed.
- `UNVERIFIED_EXPLANATION` — conceptual teaching may be shown only under a low-risk policy and with an honest status.
- `BLOCKED` — critical contradiction, high-impact unsupported claim, unsafe instruction or invalid output.

Never use a single boolean `verified` without scope. Do not convert `NOT_ASSESSED`, missing source, verifier outage or model confidence into pass.

### 4.7 Post-generation verification flow

1. Generate a structured lesson draft with stable segment IDs and claim references to the evidence bundle.
2. Extract material factual claims from the final rendered text, not only the model-provided claim list.
3. Compare extracted claims with the structured claim ledger; any unregistered material claim is `NOT_ASSESSED`.
4. Check every citation reference exists, resolves to retrieved content and points to the exact supporting span.
5. Run the claim-type-specific independent verifier/oracle.
6. Check contradictory evidence, scope, date, units, assumptions and source freshness.
7. Verify that the final text did not strengthen, generalize or alter the verified proposition.
8. Re-run verification after any factual rewrite or lesson regeneration.
9. Apply release policy by risk class.
10. Store the claim/evidence/verification bundle and expose a truthful learner-facing release state.

The generator must not be its own sole verifier. A verifier model may assist claim extraction or entailment triage, but high-impact claims require independent domain evidence/oracles and deterministic policy.

### 4.8 Risk-tiered release policy

| Risk tier | Examples | Release policy |
|---|---|---|
| Low | Basic conceptual explanation, clearly labelled analogy, simple illustrative example | May release with transparent `UNVERIFIED_EXPLANATION` if no unsafe material claim is introduced |
| Moderate | Important scientific, historical, statistical or financial-learning facts | Material claims need source support and domain checks; partial release must separate unchecked claims |
| High | Legal rights/obligations, health decisions, safety-critical engineering, high-impact personal advice | Require authoritative, current, scope-matched evidence and stronger independent checks; otherwise block or provide safe general framing |
| Critical | Instructions that could cause serious harm, unauthorized access, dangerous operational steps | Block or route to a safe response; never degrade to unverified instruction |

This is a release-risk model, not a judgement of the learner. The subject alone does not determine risk; the requested action and consequence do.

### 4.9 Learner-facing truthfulness

The UI should not show a green “verified” badge merely because an engine ran.

Suggested plain-language states:
- “এই অংশটি নির্দিষ্ট গণনা ও যাচাইয়ের মাধ্যমে পরীক্ষা করা হয়েছে।” (show the scope)
- “কিছু তথ্যের উৎস পাওয়া গেছে, তবে সব দাবি স্বাধীনভাবে যাচাই করা হয়নি।”
- “এই ব্যাখ্যার কিছু অংশ এখনো যাচাই করা হয়নি।”
- “উৎসগুলোর মধ্যে মতভেদ আছে; নিচে দুই দিকই দেখানো হয়েছে।”
- “নির্ভরযোগ্য যাচাই না থাকায় এই অংশটি দেখানো হচ্ছে না।”

For each status, expose what was checked, what was not checked and the applicable assumptions. Do not overwhelm the learner with internal diagnostics; keep full provenance in an expandable evidence view.

### 4.10 Required claim-release tests

1. A lesson with one unsupported material claim cannot receive VERIFIED_WITHIN_SCOPE.
2. A hallucinated citation or nonexistent source span is blocked.
3. A real source with lexical overlap but no entailment is not marked supported.
4. A stale source for a time-sensitive claim is rejected or qualified.
5. A legal claim with the wrong jurisdiction/effective date is rejected.
6. A calculation with wrong unit or altered input is contradicted.
7. A correct result from a single engine without independent check remains not independently verified.
8. Oracle disagreement is preserved and never resolved by model confidence alone.
9. An unregistered claim added in the final prose is caught after generation.
10. A rewrite that changes the proposition invalidates the prior verification.
11. A partial lesson preserves per-claim state and does not imply full verification.
12. Missing sources/verifier outage yields NOT_ASSESSED or policy-controlled degraded release, never pass.
13. A user-provided false premise is labelled as a premise or corrected, not silently endorsed.
14. Examples and analogies are clearly distinguished from factual assertions.
15. High-risk unsupported content is blocked.
16. Lesson release and persistence status remain separate.

---

## 5. Cross-cutting architecture decisions

### 5.1 One enforcement path

All capability invocations must converge on one Runtime admission API. Direct GlobalCore/EngineRegistry methods become private implementation details or require a validated runtime execution context. No second public execution route.

### 5.2 No excessive microservices

Retain the modular-monolith baseline. Use:
- in-process bounded handlers for proven tiny computations;
- isolated subprocess/worker for selected heavy/native handlers;
- external durable queue only when a measured long-running workload requires it;
- Supabase RLS for user-owned data, with narrowly scoped server-side privileged functions.

Do not introduce a general policy microservice, Kubernetes cluster, paid queue or external authorization vendor solely to satisfy this design.

### 5.3 Preserve the existing guest/auth contract

- No Authorization header: guest lesson route remains available.
- Supplied invalid Authorization: reject.
- Guest lesson: no durable learner profile/session persistence.
- Authenticated lesson: persist only in user-owned scope under user token/RLS.
- Shared rate limiting remains before expensive provider work.
- Production rate-limit mode must be `enforce` unless an explicit reviewed emergency exception is documented.
- Do not route learner writes through service role as a shortcut.

### 5.4 Separate status dimensions

A single `ok` field is insufficient. The API response should eventually expose distinct dimensions:
- `request_status`
- `identity_status`
- `authorization_status`
- `admission_status`
- `execution_status`
- `output_validation_status`
- `verification_status`
- `lesson_release_status`
- `persistence_status)

Each dimension may be successful, partial, failed, unknown or not applicable. A successful lesson response must not imply every dimension passed.

## 6. Priority findings

| ID | Severity | Finding | Required decision |
|---|---|---|---|
| AUTH-01 | High | Orchestrator does not require authorization receipt | Add mandatory runtime PEP contract |
| AUTH-02 | High | GlobalCore direct route has no policy boundary | Close or guard bypass surface |
| AUTH-03 | High | Plan/catalogue hash is not permission | Separate integrity and authorization |
| AUTH-04 | High | RLS migration/policy state not inspected | Audit SQL grants, policies and pgTAP tests |
| AUTH-05 | Medium/High | Rate-limit fail_open/off modes exist | Verify production env and guard configuration |
| AUTH-06 | High | Service-role usage requires narrow allow-list | Audit every service=True call and RPC |
| RUN-01 | High | In-process synchronous handler execution lacks enforced timeout | Define bounded runtime admission |
| RUN-02 | High | No hard CPU/memory isolation in current path | Classify handlers and isolate selected workloads |
| RUN-03 | High | Required fields are not typed schemas | Define real input/output schema per capability |
| RUN-04 | High | No aggregate deadline/cancellation/concurrency envelope | Add monotonic budget and bounded admission |
| RUN-05 | Medium | Exception text can flow into execution result | Stable public errors, protected diagnostics |
| REL-01 | High | Lesson API has no visible post-generation claim gate | Add claim ledger and release policy |
| REL-02 | High | EvidenceVerifier does not prove entailment/truth | Keep integrity and factual verification separate |
| REL-03 | High | needs_review is display_allowed | Make release policy consume verification status |
| REL-04 | High | Model may add claims after tool execution | Extract claims from final rendered lesson |
| REL-05 | Medium/High | response_contract verification statement is not wired into lesson path | Define one release contract and integrate once |

## 7. Implementation sequencing — not authorization to implement

1. **Security evidence completion:** inspect every Supabase migration, grants, RLS policy, RPC and database test. Audit every service-role call. Verify deployed rate-limit configuration.
2. **Runtime contract first:** define typed CapabilitySpec, ExecutionContext, AuthorizationReceipt, ResourceBudget, CancellationToken and ExecutionResult. Keep them logical contracts before code.
3. **Close bypasses:** make one runtime boundary authoritative; direct engine execution must not bypass it.
4. **Capability execution classes:** measure real handler cost and classify; do not invent limits or move all work to workers.
5. **Claim release contract:** define claim schema, verification states, risk tiers and learner display behavior.
6. **Vertical-slice proof:** implement and test one low-risk deterministic capability end-to-end before generalizing to 25 engines.
7. **Regression proof:** preserve guest/auth behavior, RLS isolation, shared rate limiting, API contract and current lesson/voice workflows.

No code changes are authorized by this document. Any implementation must be a separate reviewed batch.

## 8. Open evidence required before Batch 2 can be finalized

- [ ] Inspect `supabase/migrations/*` for all learner tables, grants and RLS policies.
- [ ] Inspect `consume_rate_limit` SQL function, atomicity, index/locking behavior and service-role grants.
- [ ] Inspect `supabase/tests/*` and run the actual RLS tests in an appropriate test database.
- [ ] Verify deployed `MINDLOOM_RATE_LIMIT_MODE` and trusted proxy hop configuration without exposing secrets.
- [ ] Enumerate all service-role call sites and justify each operation.
- [ ] Confirm whether GlobalCore.route is called outside the orchestrator.
- [ ] Inventory every capability handler and benchmark CPU/RSS/latency/input complexity.
- [ ] Verify native library behavior and whether subprocess isolation is available on the actual deployment target.
- [ ] Inspect lesson prompts and format_engine_context to determine whether failure/partial/needs_review states are preserved or lost.
- [ ] Determine whether lesson generation can introduce untracked factual claims.
- [ ] Design independent oracle/reference coverage for all 25 domains; do not infer from engine registration.
- [ ] Define user-facing verification wording and release thresholds by risk.

## 9. External security references

These sources inform the design principles; they do not prove MindLoom's own configuration is correct.

- OWASP Authorization Cheat Sheet — deny by default, least privilege, validate permissions on every request: https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
- OWASP Authorization Patterns — separate policy decision and enforcement points; keep enforcement close to protected resources: https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Patterns_Cheat_Sheet.html
- NIST SP 800-53 Rev. 5, AC-6 — least privilege applies to users and processes: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- Supabase RLS — enable RLS, define grants and per-operation policies, test allow/deny behavior; service-role keys bypass RLS and must remain server-side: https://supabase.com/docs/guides/database/postgres/row-level-security

## 10. Batch record

- Batch 2 status: **IN_RESEARCH / DRAFT — not complete, not approved**.
- Focused review completed in this document: policy authorization, runtime admission/isolation, claim-level lesson release.
- Source observations: current branch code inspected and blob hashes recorded.
- External references: OWASP, NIST and Supabase primary documentation consulted.
- Application code changed: No.
- Database/schema changed: No.
- Tests run: No; this was a source/documentation review.
- Merge/deployment: Not performed.
- Remaining work: close the evidence checklist, reconcile the unresolved implementation questions, then submit Batch 2 for owner review.

## 11. Change log

| Version | Change |
|---|---|
| 0.1 | First focused source-grounded deep review of authorization, runtime admission/resource isolation, and claim-level lesson verification/release. |
| 0.2 | Added service-role call-site inventory, assessment RPC concurrency finding, voice-job bearer-capability boundary and expanded migration evidence. |


---

## 12. Follow-up source evidence — database policies, rate-limit RPC and existing claim auditor

This section extends the first review after inspecting the complete migration tree and the relevant tests at branch commit `0d0eb443030c6c0c566a45b9aef29909ccf04f54`. It refines earlier findings; it does not change their overall conclusions.

### 12.1 RLS migration evidence

Inspected `supabase/migrations/20261216041131_mindloom_rls_access_hardening.sql` (blob `3346d5031a24e6805d978d49251cdba4384595a5`).

Observed:
- Revokes all table privileges in public from anon and authenticated, then grants only selected table/column operations to authenticated.
- Grants SELECT on student_profiles, learning_sessions, assessment_attempts, skill_mastery, error_patterns and learning_recommendations.
- Grants column-scoped INSERT/UPDATE on student_profiles and learning_sessions.
- Creates explicit own-row INSERT policies for activity_events, student_profiles and learning_sessions using auth.uid().
- Creates an own-row UPDATE policy for learning_sessions using auth.uid() in both USING and WITH CHECK.
- Grants service_role broad table and sequence privileges in public.
- Revokes anon/authenticated access to admin_audit_log and platform_settings.

Important limits:
- This migration does not itself show ALTER TABLE ... ENABLE ROW LEVEL SECURITY for the learner tables; RLS may have been enabled in the pre-existing schema, but that must be proven from the full database state.
- This migration does not define SELECT policies for the listed learner tables. Such policies may exist elsewhere or have been created earlier; this source set does not establish their exact predicates.
- The inspected repository tree contains no `supabase/tests/` pgTAP test files. `tests/test_student_access_boundaries.py` tests API behavior with mocked authentication; it is not a live Postgres RLS test.
- Therefore the migration is meaningful hardening evidence, but it is not sufficient proof of end-to-end row isolation.

**Updated conclusion:** authenticated lesson writes correctly pass the user token in the API path, and the migration shows own-row write predicates for selected tables. Do not yet claim all learner SELECT/UPDATE/DELETE paths are safe until the deployed schema, all policies/grants, views/functions and database tests are inspected.

### 12.2 Rate-limit database evidence

Inspected:
- `supabase/migrations/20261220000000_mindloom_api_rate_limits.sql` (blob `a82d08fef05df212a4a87348961f032b7a661f46`).
- `supabase/migrations/20261222090000_restore_private_api_rate_limit_rpc.sql` (blob `b4edb1f96dd8d1807693985e24f2469794d8ed6a`).
- `tests/test_rate_limiting.py` (blob `c8726d5487d900728e94183a30f09c00f21b534c`).

Observed:
- Initial migration creates `public.api_rate_limits`, enables RLS, revokes anon/authenticated, grants service_role, and defines an atomic fixed-window upsert using a primary key.
- The later migration creates `private.api_rate_limits`, revokes public/anon/authenticated schema/table access, grants schema usage and table privileges to service_role, and replaces the public RPC to update the private table.
- The final RPC validates bucket/window/limit bounds, uses a conflict-safe upsert and is executable only by service_role.
- API helper calls the RPC with service=True and sends only bucket, window and limit values; tests assert this call shape.
- Unit tests cover default enforce mode, invalid mode fallback, explicit fail_open and off modes, default fail-closed store failure, IP parsing/trusted proxy hop behavior, hashed guest buckets, user-ID buckets and no AI call after rate-limit denial.

Additional risks:
1. The later private-table migration does not show a cleanup policy/job for inactive bucket rows. Because the private table keeps one row per bucket/window, old user/IP bucket rows can accumulate indefinitely unless another cleanup mechanism exists.
2. The initial public table and its index are not dropped in the later migration. They may be unused legacy storage after the RPC replacement; verify live dependencies and retention before proposing cleanup.
3. The tests deliberately prove that fail_open and off modes allow requests under configured conditions. They are not accidental unknown values: they are explicit operational modes. Production configuration must be verified and guarded against unintended changes.
4. The final migration does not spell out SECURITY DEFINER; PostgreSQL's default is SECURITY INVOKER. The service_role caller already has the explicit private-schema/table grants, so this is consistent with the intended restricted caller model. Do not assume definer privileges.
5. The rate-limit SQL is an atomic counter, but a full production audit still needs the deployed migration version, actual grants/owners and proxy-hop configuration.

**Updated conclusion:** shared rate limiting has a stronger and more complete implementation than a declaration-only design: database-side atomic upsert, service-role-only RPC and useful unit tests exist. Remaining work is configuration verification, storage retention, deployed-schema proof and operational alerting—not replacing it with a new paid rate-limit service.

### 12.3 API authentication tests versus database authorization

Inspected `tests/test_student_access_boundaries.py` (blob `aee43e8af986283c507297df9f1c99e3d4c9d2e2`).

The tests prove at API boundary:
- no bearer session can access the intentionally public guest lesson endpoint;
- a non-bearer Authorization header is rejected;
- a verified student is passed to the lesson handler;
- progress/admin/session-completion endpoints require a bearer session;
- editable user_metadata cannot grant admin role.

The test setup explicitly turns rate limiting off because rate limiting has its own test module. These are useful route tests, but they do not test whether the database rejects cross-user SELECT/UPDATE/DELETE under real JWT claims. Do not describe them as RLS proof.

### 12.4 Existing claim auditor — important refinement

A separate module already exists: `src/engines/claim_evidence_auditor.py` (blob `7096397f0cfdcccf2f414388e6a54c6896b24146`), with tests in `tests/test_claim_evidence_auditor.py` (blob `c86392ca454d02584184590bba0edbe3e9826059`).

Observed strengths:
- extracts sentence-sized candidate claims from paragraph, warning, list and table blocks;
- excludes headings and code blocks;
- limits extraction/audit to 40 candidate claims;
- validates HTTPS host allow-list and content hash before using a source;
- compares lexical overlap and checks whether claim numeric values appear in retrieved source text;
- labels a high-overlap result `text_overlap_candidate`, not verified truth;
- explicitly sets independent_truth_verification false and warns that overlap cannot establish entailment, correctness, context, causality or factual truth.
- tests explicitly assert that overlap is only a candidate, missing numeric values are not supported, and invalid hosts/hashes are rejected.

Limitations:
- The allow-list is Wikipedia-only (English and Bengali); that is a narrow initial source set, not a universal reference system for 25 subjects.
- No semantic entailment, contradiction detection, authority ranking, source date extraction, jurisdiction matching or full evidence-span binding is implemented here.
- The 40-claim ceiling means a long lesson can have unexamined claims unless truncation is surfaced and the release gate blocks/qualifies the unexamined remainder.
- Table cells are treated as isolated strings; relationships between row headers, column headers, units and values can be lost.
- Sentence splitting is simple punctuation-based segmentation and may split abbreviations/formulas incorrectly or miss claims without sentence punctuation.
- Numeric matching is lexical presence, not numeric equivalence, unit correctness or calculation verification.
- A model can add claims in unsupported block types or content not covered by the extractor; post-render claim coverage needs a completeness check.

**Integration finding:** the inspected `api/index.py` lesson import and `_create_lesson()` path do not call ClaimEvidenceAuditor. The existence of the module and its unit tests does not establish that lesson generation uses it. No claim-level release gate is visible in the inspected endpoint.

**Updated conclusion:** MindLoom already has a conservative claim-candidate audit prototype. The correct next step is not to create a duplicate auditor. It is to research its completeness limits, define a stronger typed claim/evidence contract, wire the existing auditor only as an explicitly limited retrieval-signal stage, and add independent domain verification plus a release gate.

### 12.5 Output validator release semantics confirmed by tests

Inspected `tests/test_output_validator.py` (blob `449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44`).

Tests confirm:
- selected deterministic calculations are recomputed and marked `ready_with_checks`;
- incorrect arithmetic and selected incorrect domain outputs are blocked;
- a subject-engine result with safe structure but no independent check is marked `needs_review`;
- that `needs_review` result still has `display_allowed == True`;
- all these paths retain `independent_truth_verification == False`.

This is internally consistent with a validator that checks structure and selected calculations, but the name `release_decision` can mislead consumers into treating `ready_with_checks` as lesson-level verification. Rename/re-scope the semantic contract during implementation: output validation is a prerequisite, not final lesson release authorization.

### 12.6 Runtime evidence from existing asynchronous voice jobs

Inspected `supabase/migrations/20261222052619_mindloom_voice_generation_jobs.sql` (blob `54fb4b0bc6beae410fedbf0b2e7e4eb367f11618`) and `tests/test_voice_job_api.py` (blob `38eda46dd38367dde2029928a0c1e42a63c9d3e3`).

The voice endpoint persists job state in Supabase and uses FastAPI BackgroundTasks for execution. This provides useful status transitions, but BackgroundTasks are process-local and are not a durable worker queue: a process restart can leave a job queued/processing without a worker to resume it. The database job row does not by itself guarantee execution durability. The job GET route uses an unguessable UUID as its lookup handle; confirm the result's privacy/retention and whether the UUID is treated as a bearer capability. This is a voice-delivery workload, not evidence that the general subject-engine runtime already has a durable queue.

### 12.7 Updated evidence checklist

- [ ] Inspect actual deployed schema state, not only migration text: RLS enabled flags, grants, policies, views, functions, ownership and default privileges.
- [ ] Add/run pgTAP allow/deny tests against a disposable test database for anon, authenticated User A, authenticated User B and service_role.
- [ ] Confirm no unreviewed service-role paths can write arbitrary learner data.
- [ ] Verify production `MINDLOOM_RATE_LIMIT_MODE` and `MINDLOOM_TRUSTED_PROXY_HOPS`.
- [ ] Decide and implement retention/cleanup for private rate-limit rows; determine whether legacy public table is still referenced.
- [ ] Integrate the existing ClaimEvidenceAuditor only after defining completeness behavior; do not duplicate it.
- [ ] Add a post-generation claim completeness gate; unexamined claims must never be silently counted as supported.
- [ ] Separate output validator status from final lesson release status in the contract.
- [ ] For async jobs, specify restart recovery, lease expiry, idempotency, authorization expiry and job-result access policy.



---

## 13. Follow-up — service-role call-site and database privilege audit

**Audit snapshot:** branch `docs/mindloom-architecture-plan`, commit `bdccfce4a5c90aacd117c8d7d0b186ec4f00ed7e`. This is a source audit, not a live Supabase database inspection. The call-site review below enumerates the service-role operations found in `api/index.py` and the dedicated admin script; it does not claim that every Python file in the repository has undergone a complete static scan.

### 13.1 Service-role call-site inventory

The common helper `_sb_request(..., service=True)` selects `SUPABASE_SERVICE_ROLE_KEY` or `SUPABASE_SECRET_KEY`, sends it as the `apikey` header, and deliberately does not send a user Authorization JWT. Therefore these requests execute with service credentials and do not receive the normal end-user RLS identity. `_service_rows` is a convenience wrapper around that privileged path.

| Area | Source operation | Server-side purpose | Security assessment / required guard |
|---|---|---|---|
| Shared rate limiting | `POST /rest/v1/rpc/consume_rate_limit` via `_consume_rate_limit` | Atomic shared quota counter across API instances | Narrowest currently observed use: fixed RPC and three server-generated arguments. Keep RPC execute permission service-role-only; never accept arbitrary RPC/table identifiers from clients. |
| Voice-job retention | `DELETE /rest/v1/voice_generation_jobs?expires_at=lt...` via `_prune_voice_jobs` | Remove expired voice jobs | Fixed table and expiry predicate; verify deletion volume is bounded and cleanup cannot become a request-amplified expensive scan. |
| Voice-job lifecycle | `PATCH /rest/v1/voice_generation_jobs?id=eq...` via `_update_voice_job` | Mark processing/completed/failed and store result | Job ID is server-created; constrain permitted state transitions and update fields. No user ownership column is present in the inspected job schema. |
| Voice-job read | `GET /rest/v1/voice_generation_jobs?id=eq...` via `_get_voice_job` | Poll a job by UUID while unexpired | UUID is effectively a bearer capability. The GET route has no user authentication or ownership binding; protect the ID from logs/referrers, set no-store response policy, rate-limit polling, and retain short expiry. |
| Voice-job creation | `POST /rest/v1/voice_generation_jobs` in `create_lesson_voice_job` | Persist queued state before local BackgroundTask starts | Server generates UUID and fixed status; request is rate-limited. Guest access is intentionally supported. Job row does not bind creator identity or tenant. |
| Assessment question reuse/read | `GET /rest/v1/assessment_questions` via `_service_rows` | Reuse unexpired, unsubmitted questions for the authenticated learner/session/skill | Session is fetched through user JWT first; student ID is derived from verified auth user and query filters by it. Because service role bypasses RLS, server-side ownership predicates are a security-critical invariant and must remain derived from verified identity, never request-supplied user IDs. |
| Assessment question creation | `POST /rest/v1/assessment_questions` in question generation | Store server-generated questions and answer keys | `student_id` is populated from verified user identity and session fields from the user-scoped session lookup. Keep answer-key columns inaccessible to clients; table grants currently reserve direct access for service_role. |
| Assessment submission question lookup | `GET /rest/v1/assessment_questions` in submit route | Load answer key and verify question belongs to the authenticated user | Query filters on both the verified user ID and submitted question ID. The service-role path bypasses RLS, so this filter is the effective application-level ownership check. |
| Assessment grading/mastery | `POST /rest/v1/rpc/record_assessment_result` | Atomically record attempt, update mastery/errors/recommendations, mark question submitted | RPC is service-role-only and SECURITY INVOKER. The function trusts its arguments; the API currently builds them from the previously fetched question row and verified user. Add a transactionally enforced question ownership/submission guard inside the function before treating this as race-safe. |
| Admin overview | `GET` queries for activity, profiles and sessions in `admin_overview` | Aggregate platform-wide admin dashboard | Route verifies Supabase Auth user and checks server-controlled `app_metadata.role == admin` before service reads. Preserve this check; never use editable `user_metadata` for admin authority. Limit returned fields/rows and log access. |
| Admin bootstrap utility | `scripts/grant_admin.py` | Operator-run role assignment using service credential | This is an out-of-band privileged script, not a learner request path. Keep it manual/operator-only, never expose it as a model tool or public endpoint, and audit execution. |

**Important scope note:** the API source contains a generic privileged request helper. Its current call sites use fixed table/RPC paths and server-derived predicates, but the helper itself is powerful. Future code review should reject any path/table/filter/method assembled from untrusted request fields.

### 13.2 Assessment RPC: a concrete concurrency and integrity gap

The migrations `20261216050000_mindloom_assessment_mastery_pipeline.sql` and `20261216050500_mindloom_adaptive_recommendations.sql` define `record_assessment_result(...)` as `SECURITY INVOKER`, revoke execution from PUBLIC/anon/authenticated, and grant execution to service_role.

The API verifies a bearer token, reads the question with a service-role query filtered by the verified user's ID, checks `submitted_at` and expiry, then calls the RPC. This is a useful server-side boundary, but two correctness properties are not guaranteed by the SQL function itself:

1. The function does not first lock and validate the canonical question row against every supplied argument. Its final UPDATE uses both question ID and student ID, but does not check the affected-row count before returning success.
2. The API's `submitted_at` check and the RPC write are separate requests. Two concurrent submissions can both observe `submitted_at IS NULL`, both insert assessment attempts, and both update mastery before either request observes the other's submission.

**Architecture requirement:** make assessment submission one database transaction whose first step claims the exact unsubmitted, unexpired question for the verified student (e.g. conditional UPDATE ... WHERE submitted_at IS NULL RETURNING, with ownership/expiry checks). Only the transaction that claims one row may insert the attempt and update mastery. Recompute/validate all grading inputs from the canonical question row; do not trust caller-supplied subject, skill, answer key or mastery deltas. Return a stable already-submitted result for a losing concurrent request. This is a design finding only; no migration or code change was made.

### 13.3 Voice-job bearer-capability boundary

The inspected voice-job table contains UUID primary key, status, result, error, created_at and expires_at; it has no owner/user column. The API creates jobs with server-generated UUIDs, and the unauthenticated GET endpoint returns the job result to anyone presenting that UUID before expiry.

This is an intentional bearer-capability design in the current code, not ordinary authenticated row ownership. Its security depends on UUID unpredictability, short retention, no identifier leakage, polling abuse controls and response-cache behavior. It is not equivalent to per-user authorization. If product requirements later require private per-user audio history, the schema and API need an owner binding and user-scoped read path; do not silently change guest voice generation into a sign-in requirement.

### 13.4 Database migration evidence — refined conclusions

Additional inspected migrations:

- `20261216043000_mindloom_general_subject_sessions.sql` (blob `28526183269e1d0dc7b29e3d68754b88348b6489`): changes the allowed subject constraint for learning_sessions; no RLS policy change.
- `20261216043500_mindloom_persist_lesson_content.sql` (blob `dba42dc535c5634fda7f8316b573882dfc491f65`): adds bounded JSON lesson_content and grants authenticated INSERT on that column; it does not add a row-ownership policy.
- `20261216050000_mindloom_assessment_mastery_pipeline.sql` (blob `639244f4d8727fa5ccbb55276de0a35b0dae2ffd`): enables RLS on assessment_questions, revokes anon/authenticated, grants CRUD to service_role, creates service-role-only grading RPC.
- `20261216050500_mindloom_adaptive_recommendations.sql` (blob `502616e7a11b7ef42bd6bb33eb4a906fbd4f7006`): replaces grading RPC with adaptive recommendation transitions; retains service-role-only execute grant and SECURITY INVOKER.
- `20261222052619_mindloom_voice_generation_jobs.sql` (blob `54fb4b0bc6beae410fedbf0b2e7e4eb367f11618`): enables RLS on voice_generation_jobs, revokes anon/authenticated and grants all to service_role.

The earlier RLS conclusion remains: the inspected migrations do not establish the complete effective policy state for all learner tables. In particular, broad table grants and SELECT grants must be interpreted together with RLS enablement and policies from the entire migration history and live catalog. A migration file is not proof that it was applied to the connected production project.

### 13.5 Updated risk register

| ID | Severity | Finding | Next evidence/design action |
|---|---|---|---|
| AUTH-09 | High | Service-role access is broader than a single isolated operation; multiple routes use privileged REST reads/writes | Maintain an explicit per-callsite allow-list; prohibit client-controlled table/path/method; audit logs and returned columns |
| AUTH-10 | High | Assessment ownership is enforced in API predicates because service_role bypasses RLS | Keep user ID server-derived; add DB-side canonical question ownership and atomic claim guard |
| AUTH-11 | High | Assessment submission has a check-then-act race across API request and RPC | Move claim, attempt insert, mastery update and recommendation update into one transaction |
| AUTH-12 | Medium/High | Voice-job result is readable by anyone holding the UUID | Treat UUID as bearer secret; add no-store, polling limits, leakage controls and short TTL; owner binding only if product scope requires it |
| AUTH-13 | Medium | Privileged admin reads rely on app_metadata role gate | Preserve server-controlled role source; least-privilege selected columns and audit admin access |
| DB-01 | High | Live RLS state and complete policies remain unverified | Inspect pg_class.relrowsecurity, grants, policies, views, functions, owners and default privileges in connected Supabase project |
| DB-02 | Medium | Private rate-limit table cleanup/legacy public table status remains unknown | Verify deployed references and retention; define bounded cleanup without adding a paid service |

### 13.6 Updated evidence ledger

| Source | Blob SHA | Evidence |
|---|---|---|
| `api/index.py` | `808cb69f474dcd10e5d2ab587dcc5e01ec721833` | Service-role helper and call sites for rate limits, voice jobs, assessment storage/grading and admin overview |
| `scripts/grant_admin.py` | `64be3e265256bb18359bdc462ca80ee77bcdb2d9` | Operator-only service-key admin bootstrap utility |
| `20261216050000_mindloom_assessment_mastery_pipeline.sql` | `639244f4d8727fa5ccbb55276de0a35b0dae2ffd` | Assessment question RLS/grants and service-only grading function |
| `20261216050500_mindloom_adaptive_recommendations.sql` | `502616e7a11b7ef42bd6bb33eb4a906fbd4f7006` | Updated grading/recommendation function and execute grant |
| `20261222052619_mindloom_voice_generation_jobs.sql` | `54fb4b0bc6beae410fedbf0b2e7e4eb367f11618` | Voice job table RLS and service-role grants |
| `20261216043000_mindloom_general_subject_sessions.sql` | `28526183269e1d0dc7b29e3d68754b88348b6489` | Session subject constraint only |
| `20261216043500_mindloom_persist_lesson_content.sql` | `dba42dc535c5634fda7f8316b573882dfc491f65` | Lesson JSON column constraint and authenticated column grant |

### 13.7 Remaining proof checklist

- [ ] Complete a repository-wide static inventory of every `service=True`, service-key reference and privileged RPC caller (this addendum is a scoped API/admin call-site audit, not a claim that every Python file was exhaustively scanned).
- [ ] Verify actual Supabase project migration history and live catalog: RLS enabled flags, all policies, grants, owners, default privileges, views and functions.
- [ ] Prove User A cannot read/update/delete User B's profile, session, assessment, mastery, error and recommendation rows using real JWTs in a disposable database.
- [ ] Add atomic assessment-submission concurrency tests at the database transaction boundary.
- [ ] Verify voice job polling cache headers, rate limits, identifier leakage paths and cleanup behavior.
- [ ] Verify production rate-limit mode and trusted proxy hops through deployment configuration without exposing secret values.
- [ ] Verify the legacy public rate-limit table is unused before any cleanup proposal.

**Updated status:** the source-level service-role audit is materially more complete, and it exposed a concrete assessment check-then-act race plus an explicit UUID bearer-capability voice-job boundary. These findings refine the target architecture; they do not authorize implementation. Batch 2 remains `IN_RESEARCH / DRAFT`.


---

## Supplemental boundary — platform authorization is not copyright permission (Batch 98)

The API's authorization decision answers whether a principal may perform an action within MindLoom (for example, read their own uploaded file or access a tenant-scoped source). It does not answer whether MindLoom has legal permission to OCR, store, embed, retrieve, transmit, translate, display or train on that source.

Keep these decisions separate:
- **G14 authorization:** principal, tenant, scope and application permission;
- **G15 provenance/claim semantics:** evidence lineage, factual confidence and limitations;
- **G20 source-rights/operation permission:** licence or counsel-approved legal basis for the exact source operation.

A successful authentication check, RLS policy, user upload, citation or source URL does not satisfy G20. Rights revocation/expiry must disable affected source operations independently of user access permissions. See docs 95–100 and the proposed G20 gate in doc 16.

This is a documentation proposal. No policy engine or source-ingestion code was changed.
