# 04 — Runtime Execution Contract

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 2 — Global Core Execution Architecture  
**Status:** IN_RESEARCH / DRAFT — proposed contract, not implementation  
**Version:** 0.1  
**Scope:** Typed execution context, authorization receipt, resource budget, cancellation, idempotency, execution result, lifecycle and acceptance criteria.

> This document defines a target contract for the existing modular architecture. It does not claim these types or guarantees already exist in code. No application code, database schema, deployment or test suite is changed by this document.

## 1. Executive decision

All executable Subject Engine capabilities and shared tools must pass through one authoritative Runtime Admission boundary. A router, planner, model, engine registry or direct `GlobalCore` caller may propose work, but none may bypass authorization, typed input validation, resource admission, cancellation/deadline propagation, output validation or audit events.

The first deployment shape remains a modular monolith. The contract is transport-neutral and can later be implemented in-process, in a bounded worker process or through a durable queue without changing the semantic meaning of the request/result envelope.

**Non-goals:** creating 25 topic engines; introducing microservices/Kubernetes; installing dependencies on demand; treating a successful handler call as proof of correctness; granting engine code database/service credentials; or making every simple lesson a durable job.

## 2. Contract principles and trust boundaries

1. **Server authority:** identity, policy, budgets, deadlines, capability version and persistence scope are established or verified server-side.
2. **Least authority:** an engine receives only the inputs and narrowly scoped handles needed for its declared capability. It does not receive the caller's bearer token, Supabase service key or unrestricted database client.
3. **No ambient execution:** no direct handler invocation outside the runtime admission boundary.
4. **Immutable after admission:** the admitted execution envelope is immutable. A changed capability, input, policy decision or resource budget requires a new admission decision.
5. **Bounded by construction:** every execution has a deadline, resource envelope, concurrency class and cancellation path. Missing limits do not mean unlimited.
6. **Truthful outcomes:** completed, partially completed, rejected, inconclusive, failed, timed out and cancelled are distinct outcomes.
7. **Version-bound:** the plan binds to the exact capability manifest/schema and policy versions used to authorize it.
8. **No privilege escalation through content:** learner prompts, topic names, retrieved documents, engine output and model-generated plans are data, not authority.
9. **Side effects are explicit:** reads, writes, external calls, persistence and long-running work are declared separately and authorized at their enforcement boundary.
10. **Verification is separate:** runtime success does not set a claim to verified or a lesson to releasable.

### 2.1 Trust zones

| Zone | Trusted contents | Untrusted contents | Required boundary |
|---|---|---|---|
| API ingress | Server configuration, verified token claims, server-generated request ID | Prompt, headers not validated, user-selected subject/topic | Parse, size limits, authentication semantics, rate limit |
| Interpretation/planning | Versioned schemas, allow-listed capability catalogue | LLM/router/planner proposals and extracted values | Strict schema, provenance and semantic checks |
| Policy control | Server policy, principal, resource ownership facts | Client claims of role/tenant/permission | PDP decision and server-minted receipt |
| Runtime | Admission service, measured resource policy, approved executor | Capability payload and dependencies until validated | PEP, capacity and budget reservation |
| Engine sandbox | Narrow typed input and declared tool handles | Retrieved content and tool output | Isolation, output schema and egress controls |
| Persistence | Server-derived ownership, released output | Model-provided owner IDs, arbitrary SQL/table names | Dedicated persistence boundary and DB policy |
| Teaching delivery | Released lesson artifact and evidence status | Unreleased intermediate output | Release gate and safe rendering |

## 3. Canonical typed envelopes

These are conceptual schemas. Exact programming-language classes, serialization format and storage layout are implementation decisions to be validated against the repository and deployment.

### 3.1 ExecutionContext

One context represents one admitted capability invocation, not the entire conversation.

| Field | Required | Meaning / constraint |
|---|---:|---|
| `execution_id` | Yes | Server-generated unique identifier for this invocation |
| `request_id` | Yes | Correlation ID shared by all stages of the user request |
| `parent_execution_id` | No | Parent node for a composed plan; must refer to same request |
| `principal` | Yes | Server-verified principal descriptor: guest or authenticated subject |
| `tenant_scope` | Conditional | Server-resolved tenant/organization boundary; never copied blindly from prompt |
| `subject_resolution` | Yes | Canonical subject ID, source (explicit/inferred), confidence/evidence and resolver version |
| `capability_ref` | Yes | Capability ID plus manifest and input/output schema versions |
| `plan_ref` | Yes | Plan ID, plan version and immutable plan digest |
| `authorization_receipt_ref` | Yes | Reference to validated server-issued receipt; no client-supplied receipt is trusted |
| `deadline` | Yes | Absolute expiry plus server monotonic deadline established at ingress |
| `resource_budget_ref` | Yes | Immutable budget reservation or reservation handle |
| `cancellation_ref` | Yes | Server-managed cancellation handle; not a user-controlled boolean |
| `idempotency_scope` | Conditional | Required for retryable side effects; scoped by principal/action/resource |
| `trace_context` | Yes | Trace/span context with bounded baggage; no secrets or learner content |
| `locale` | Yes | Validated language/locale hint for output and teaching |
| `data_classification` | Yes | Minimum classification required for inputs/outputs |
| `created_at` | Yes | Server timestamp |
| `context_version` | Yes | Schema version for forward/backward compatibility |

**Forbidden context fields:** raw Authorization header, provider API keys, Supabase service-role key, unrestricted database client, arbitrary filesystem path, arbitrary network URL, user-supplied policy decision, or an unvalidated admin flag.

The context is immutable after admission except for separately recorded lifecycle observations (start/end timestamps, actual resource usage, status and trace events). Observations must not mutate the authorization scope.

### 3.2 Principal descriptor

Principal is a discriminated union:

- `GUEST`: anonymous public learning access, no learner-profile ownership and no private persistence scope by default.
- `USER`: verified authenticated subject ID and explicitly resolved tenant scope where applicable.
- `SERVICE`: narrowly identified internal workload identity, permitted only for server-to-server operations with explicit policy.

A missing Authorization header may continue to use the existing guest lesson path. A supplied but invalid token must remain rejected and must never silently downgrade to GUEST. Subject selection does not alter principal type or permissions.

### 3.3 AuthorizationReceipt

The Policy Decision Point (PDP) issues a short-lived receipt after evaluating the exact requested action. The Policy Enforcement Point (PEP) validates it at runtime admission and again at sensitive side-effect boundaries.

| Field | Meaning |
|---|---|
| `receipt_id` | Unique server-generated identifier |
| `issuer` | Trusted policy service/version |
| `subject_binding` | Principal type and verified subject/tenant binding |
| `action` | Exact action/capability identifier and version |
| `resource_scope` | Exact resource IDs or constrained resource class |
| `decision` | ALLOW, DENY, REQUIRE_CLARIFICATION, REQUIRE_HUMAN_APPROVAL or bounded ALLOW_DEGRADED |
| `policy_version` | Immutable policy revision |
| `constraints` | Allowed data classes, side effects, egress profile, output restrictions and budget ceiling |
| `issued_at`, `expires_at` | Short validity interval; reject expired receipt |
| `nonce` | Replay resistance where required |
| `integrity_proof` | Server-side signature/MAC or opaque server-stored receipt reference |

Rules:
- The client and LLM cannot mint, edit, extend or broaden a receipt.
- A receipt for capability A cannot authorize capability B, even if both belong to one Subject Engine.
- A receipt for read cannot authorize write; a receipt for one learner cannot authorize another learner.
- Receipt validity is rechecked immediately before irreversible or externally visible side effects.
- Revocation/policy-version changes must invalidate affected receipts; the exact revocation mechanism is an implementation decision.
- Do not place sensitive claims or secrets in a client-readable signed token. Prefer an opaque reference when server-side lookup is feasible.
- Human approval is reserved for high-impact, irreversible, administrative or security-sensitive operations, not ordinary educational calculations.

### 3.4 ResourceBudget

Budget is a multidimensional ceiling, not one arbitrary timeout value.

| Dimension | Contract |
|---|---|
| Wall-clock | Absolute deadline; queue wait and execution share the request/job deadline unless policy explicitly creates a separately bounded durable job |
| CPU | Maximum CPU time or execution-class-specific allowance, measured for the actual isolation mechanism |
| Memory | Maximum resident/working memory where the executor can enforce it |
| Concurrency | Per-request plan fan-out, per-principal and per-capability in-flight ceilings |
| Queue | Bounded queue depth, admission wait and queue expiry |
| Input | Maximum bytes, token count, collection length, graph/node count or domain-specific complexity |
| Output | Maximum bytes/items/claims/attachments and serialization depth |
| Network | Allow-listed destinations, connect/read timeout, response-byte cap, redirect and retry ceiling |
| Dependency | Approved installed package/version set; no request-time package installation or downloads |
| Cost | Provider/tool-call budget where metering is available; hard stop when exhausted |

No numeric defaults are declared here. They must be set from representative benchmark data, platform limits, provider quotas and safety margin. A budget that cannot be enforced by the chosen executor must be labelled advisory and must not be represented as a hard isolation guarantee.

Budget reservation is atomic with admission for scarce shared resources. Release unused reservations on terminal completion, cancellation, timeout or failed start. Actual usage is recorded separately from the reserved ceiling.

### 3.5 CancellationToken

Cancellation is a server-managed execution control with:

- execution ID and generation/fencing value;
- cancellation state and reason;
- deadline linkage;
- propagation to child plan nodes;
- an executor-specific signal/handle;
- timestamp and actor/source (deadline, user cancel, parent failure, operator).

Cancellation is cooperative for ordinary in-process Python code. It is not a hard kill for arbitrary native code, blocked system calls or non-cooperative dependencies. A hard stop requires a separately killable process/container/worker with OS-level limits. Thread cancellation must never be advertised as guaranteed termination.

Cancellation semantics:
- Before start: do not start; release reservations.
- During safe in-process work: check at defined checkpoints and stop cooperatively.
- During isolated work: signal then enforce a bounded grace period, followed by executor termination if supported.
- During external I/O: cancel where supported; otherwise stop waiting and ensure late responses cannot commit side effects.
- After a side effect has committed: cancellation cannot pretend to roll it back. Return a truthful partial/committed outcome and use compensation only where explicitly designed.
- Parent cancellation propagates to children, but one child failure does not automatically cancel independent siblings unless the plan's failure policy requires it.

### 3.6 ExecutionResult

Every execution returns one typed result envelope, including failure.

| Field | Meaning |
|---|---|
| `execution_id` | Matches admitted context |
| `capability_ref` | Exact capability and version executed |
| `status` | COMPLETED, PARTIAL, REJECTED, NEEDS_CLARIFICATION, NEEDS_APPROVAL, INCONCLUSIVE, FAILED, TIMED_OUT or CANCELLED |
| `output` | Typed capability output; absent when no valid output exists |
| `validation` | Schema/semantic validation status and issue codes |
| `verification` | Separate domain-verification state and evidence references; never inferred from status=COMPLETED |
| `resource_usage` | Measured usage and measurement limitations |
| `side_effects` | Explicit committed/not-committed/unknown outcomes with safe references |
| `retry_advice` | NEVER, SAFE, SAFE_WITH_SAME_IDEMPOTENCY_KEY or REQUIRES_RECONCILIATION |
| `error` | Stable public error code and safe message; internal diagnostic reference kept server-side |
| `started_at`, `finished_at` | Server timestamps |
| `trace_ref` | Trace reference without exposing internal secrets |

Never return raw stack traces, provider credentials, SQL, internal filesystem paths or unrestricted exception text to the learner. Preserve a safe error code and correlation ID for support/debugging.

## 4. Runtime Admission protocol

The single authoritative admission pipeline is:

1. **Resolve capability:** load exact registered capability/version from the canonical manifest. Reject unknown, disabled, stale or ambiguous capability references.
2. **Verify plan binding:** check plan digest, manifest version, input/output schema versions and dependency edges.
3. **Validate principal:** verify guest/authenticated/service identity using existing auth semantics. No invalid-token downgrade.
4. **Validate authorization receipt:** bind principal, action, resource scope, policy version, expiry and constraints.
5. **Validate typed input:** parse strict schema, size and domain invariants; preserve source provenance and units where applicable.
6. **Resolve dependencies:** confirm required packages/services are installed, version-compatible and healthy. Never install on demand.
7. **Classify execution:** select a declared execution class and isolation mechanism based on capability manifest and measured risk.
8. **Reserve capacity and budget:** enforce bounded concurrency, queue and resource ceilings; reject/backpressure if unavailable.
9. **Create execution context:** mint execution/cancellation/idempotency handles and bind immutable refs.
10. **Execute through approved adapter:** engine receives only typed input and scoped tools; no direct bypass.
11. **Enforce deadline/cancellation:** propagate remaining deadline and cancellation state to every child/tool.
12. **Validate output:** schema, size, allowed side effects, output classification and domain-specific invariants.
13. **Record outcome:** measured resources, typed status, safe diagnostics and trace events.
14. **Release resources:** release reservations, close handles and terminate isolated process when needed.
15. **Return typed result:** caller must preserve partial/failure/verification distinctions.

Admission rejection must occur before capability code or protected side effects begin. Capacity exhaustion is a normal typed result (e.g. REJECTED with a retry hint), not a reason to bypass limits.

## 5. Execution classes and enforcement

| Class | Work profile | Default placement | Minimum controls |
|---|---|---|---|
| A — bounded deterministic | Small, predictable calculation or pure transformation | In-process | Strict schema, complexity cap, deadline checks, bounded output |
| B — measured compute | Moderate CPU/memory work with known profile | In-process only after measurement | Global/per-capability concurrency, budget, cancellation checkpoints, output cap |
| C — native/heavy compute | Native extensions, untrusted or potentially non-cooperative computation | Isolated process/worker | OS-enforced CPU/memory/time, kill, restricted filesystem/network, bounded IPC |
| D — external I/O | Web/API/provider/database interaction | Controlled I/O adapter | Egress allow-list, DNS/redirect controls, connect/read timeout, response cap, bounded retries |
| E — durable long-running | Work that must outlive request/process lifetime | Durable queue/worker only when justified | Lease, heartbeat, fencing token, expiry, cancellation, idempotency, dead-letter and recovery |

Class is declared and reviewed per capability; the model cannot choose a weaker class. A capability may require a stricter class depending on input size or data classification, never a weaker one.

Lazy-loading optional libraries is a startup/efficiency optimization only. It does not replace sandboxing, budgets or concurrency control.

## 6. Composition and DAG semantics

- A single capability is the default; create a DAG only when independent steps or explicit dependencies justify it.
- Each node has its own execution ID, typed context, receipt scope, budget slice and result.
- Parent plan budget is a hard aggregate ceiling; child budgets cannot exceed it.
- Dependencies consume validated outputs only. A failed/partial upstream result cannot be silently treated as complete input.
- Parallel fan-out is bounded. The planner cannot set arbitrary concurrency.
- Side-effecting nodes require explicit ordering and idempotency strategy.
- A plan's final status is derived from child outcomes and declared failure policy; it cannot hide failed nodes.
- Child retries use the same idempotency key only when the operation's contract explicitly guarantees deduplication.
- Cycles, undeclared edges, duplicate node IDs, missing dependencies and unbounded fan-out are rejected before execution.

## 7. Idempotency, retry and recovery

Idempotency is mandatory for retriable side effects, not necessarily for pure deterministic calculations.

Key scope must bind:
- verified principal or service identity;
- action/capability and version;
- canonical resource scope;
- canonicalized input digest;
- operation purpose.

The server stores or delegates an idempotency record with states such as RESERVED, IN_PROGRESS, COMMITTED, FAILED_RETRYABLE, FAILED_FINAL and UNKNOWN_REQUIRES_RECONCILIATION. A duplicate request must return the original committed outcome or a stable in-progress state, not repeat the side effect.

Retry policy:
- Retry only typed transient failures and only within the original deadline/budget.
- Use bounded exponential backoff with jitter for external transient failures.
- Never retry authorization denial, invalid input, unsupported capability or deterministic validation failure.
- A timeout after an external side effect may have committed is UNKNOWN, not safe-to-retry.
- Do not retry by silently switching to a different provider/model/tool if that changes semantics or data boundary; policy must authorize fallback.
- Database operations that must be atomic (e.g. assessment question claim + attempt + mastery transition) belong in one database transaction, not a sequence of client-side requests.

## 8. Security and failure invariants

The runtime must enforce:

- no execution without a current server-validated receipt;
- no caller-controlled table, RPC, filesystem path, shell command or unrestricted URL;
- no service-role credentials passed into an engine or model context;
- no cross-user resource access based only on model output or request-supplied IDs;
- no privilege inheritance from parent plan beyond explicitly scoped child receipts;
- no unbounded recursion, loops, fan-out, input, output, queue or retries;
- no hidden downgrade from isolated execution to in-process execution;
- no false success after timeout, cancellation or partial side effect;
- no lesson-release decision based solely on handler completion;
- no sensitive raw prompt/result in ordinary operational logs;
- no request-time package installation or dependency mutation.

Typed error categories should include INVALID_CONTEXT, UNKNOWN_CAPABILITY, VERSION_MISMATCH, AUTH_DENIED, RECEIPT_EXPIRED, INPUT_INVALID, DEPENDENCY_UNAVAILABLE, CAPACITY_EXHAUSTED, BUDGET_EXCEEDED, DEADLINE_EXCEEDED, CANCELLED, EXECUTOR_CRASHED, OUTPUT_INVALID, VERIFICATION_INCONCLUSIVE, SIDE_EFFECT_UNKNOWN and INTERNAL_ERROR. Public messages are mapped from stable codes; internal detail remains protected.

## 9. Observability and audit event contract

Every transition emits a structured event with:
- request ID, execution ID, parent ID and trace/span reference;
- lifecycle stage and component/capability version;
- principal category (not raw token), policy/receipt reference;
- status/error code and elapsed duration;
- reserved and measured budget dimensions;
- executor class and isolation mechanism;
- side-effect state and idempotency reference;
- evidence/verification reference where applicable.

Do not log bearer tokens, service keys, raw authorization receipts, complete learner prompts, private retrieved documents, answer keys or voice result payloads by default. Sensitive debugging requires a separately authorized, time-bounded access path.

Metrics should distinguish admission wait, queue wait, execution time, validation time, external I/O time, cancellation latency, resource use, rejection reason, retry count and result status. Aggregate metrics must not be used to infer per-user permission.

## 10. Required failure-state behavior

| Scenario | Required result | Must not happen |
|---|---|---|
| Invalid supplied auth token | AUTH_DENIED | Downgrade to guest |
| Missing/expired receipt | AUTH_DENIED or RECEIPT_EXPIRED | Execute using manifest hash alone |
| Unknown capability version | VERSION_MISMATCH | Fall back to a similarly named handler |
| Queue/capacity full | CAPACITY_EXHAUSTED | Spawn unbounded tasks |
| Deadline expires before start | DEADLINE_EXCEEDED | Start work after deadline |
| Native worker exceeds hard limit | TIMED_OUT/EXECUTOR_CRASHED | Claim thread cancellation killed it |
| Parent plan cancelled | Child cancellation propagated | Continue hidden child side effects |
| External timeout after possible commit | SIDE_EFFECT_UNKNOWN | Blind retry |
| Output schema invalid | OUTPUT_INVALID | Render as a valid lesson |
| Handler completed but oracle disagrees | INCONCLUSIVE/FAILED verification | Mark verified because code returned |
| Guest attempts learner-profile persistence | AUTH_DENIED or no persistence path | Persist under a fabricated identity |

## 11. Existing-source reconciliation required before implementation

The source audit recorded in [03 — Policy, Runtime & Claim Release Review](03-policy-runtime-claim-release-review.md) already shows:
- synchronous in-process execution through registry/orchestrator/GlobalCore paths;
- no demonstrated universal admission boundary, hard per-capability isolation or enforceable cancellation;
- catalogue resource profiles and timeout policy not yet measured/enforced;
- current output/error paths need safe typed status mapping;
- guest access and invalid-token rejection are intentional invariants;
- voice BackgroundTasks are process-local, not durable;
- service-role calls exist in the API for narrowly identified rate-limit, voice-job, assessment and admin operations.

Before code is changed, reconcile these proposed contracts against every direct execution path and every service-role call site. Preserve current guest behavior and authenticated ownership. Do not assume that a BackgroundTask is a durable Class E worker.

## 12. Non-dummy verification plan

These are required evidence-producing tests, not a request to create placeholder tests.

1. **Authorization binding:** capability A receipt cannot execute capability B; expired, revoked, wrong-principal, wrong-tenant and wrong-resource receipts are rejected.
2. **Guest boundary:** guest conceptual lesson remains possible; guest cannot read/write learner profile or assessment state.
3. **Invalid-token semantics:** missing header remains guest where allowed; malformed/expired supplied token is rejected.
4. **Bypass resistance:** direct GlobalCore, registry and engine handler entry points cannot execute outside admission.
5. **Budget enforcement:** measured CPU/memory/input/output/concurrency/queue limits reject or terminate at the correct boundary.
6. **Hard isolation:** a deliberately non-cooperative native/process workload is terminated by the OS isolation mechanism, not merely abandoned by a thread timeout.
7. **Cancellation propagation:** parent cancellation reaches children; late worker completion cannot commit stale side effects.
8. **Deadline accounting:** queue wait plus execution cannot exceed the admitted absolute deadline.
9. **Idempotency race:** concurrent duplicate submissions produce one committed side effect and stable duplicate responses.
10. **Unknown commit:** timeout after simulated commit returns UNKNOWN_REQUIRES_RECONCILIATION and does not blindly repeat.
11. **Output safety:** malformed/oversized/secret-bearing outputs are rejected or safely redacted before delivery.
12. **Version pinning:** manifest/schema/policy changes invalidate stale plans/receipts as specified.
13. **Observability privacy:** logs contain correlation references and safe codes, not credentials, raw prompts or private learner data.
14. **Load and fairness:** bounded queue/backpressure and per-principal/per-capability fairness hold under measured concurrent load.
15. **Regression:** existing guest authentication, rate limiting, lesson generation, voice failure isolation and persistence tests remain valid.

Every test must assert a meaningful security, correctness, resource or user-visible invariant. Do not use dummy engines or fake success responses to inflate coverage.

## 13. Open decisions — evidence required

- Which existing execution entry points can be made private behind one admission API without breaking tests/public imports?
- Which capabilities belong to Classes A/B/C/D/E based on actual benchmark and dependency inspection?
- Which deployment-supported process isolation mechanism is available on the free-tier Render environment?
- Which cancellation primitives are supported by each executor and external provider?
- Should receipts be opaque server-side records or signed short-lived artifacts for each execution class?
- Which side effects currently lack idempotency keys/unique constraints?
- What is the minimum trace/event retention policy compatible with privacy and cost?
- Which work truly needs durable queue semantics rather than synchronous request handling?
- What budget ceilings are supported by real measurements and deployment limits?

No numeric budget, process topology or new paid infrastructure is approved by this draft.

## 14. Change record

| Version | Change |
|---|---|
| 0.1 | Initial typed runtime contract: execution context, principal, authorization receipt, multidimensional budget, cancellation, result envelope, admission lifecycle, execution classes, DAG semantics, idempotency, observability and non-dummy acceptance plan. |

**Current status:** IN_RESEARCH / DRAFT. Source reconciliation and independent review remain required. No application code, migration, tests, merge or deployment changed.
