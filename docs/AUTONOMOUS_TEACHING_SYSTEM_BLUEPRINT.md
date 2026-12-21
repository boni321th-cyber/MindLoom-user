# Autonomous Teaching System Blueprint

## Purpose

MindLoom should be an autonomous teaching system, not an unrestricted general-purpose
agent. It should independently understand, investigate, compute, verify, teach, adapt
and follow up on a learner's request while remaining bounded, inspectable, resource-aware
and safe.

Autonomy is measurable, not a label. An LLM writing a plan or calling tools is not
sufficient. The plan must use real declared capabilities; execution must be policy-
controlled; results must be checked; failures must cause a safe re-plan or clear
limitation; and teaching outcomes must be measured.

## First-principles derivation

Start from the learner's actual goal:

1. What is the learner asking to understand or accomplish?
2. What evidence and prerequisites are needed?
3. What is the smallest set of capabilities that can do the work?
4. Which implementation is correct and compatible with this device?
5. What evidence would detect a wrong result?
6. What explanation, board representation, example or question will help?
7. How will MindLoom know whether the learner understood?

This yields a bounded loop:

**Observe → Interpret → Plan → Authorize → Execute → Verify → Teach → Evaluate → Adapt**

The loop has a deadline, maximum planning iterations, tool-call budget, token/cost
budget, CPU/RAM budget and explicit stop conditions. Replanning is allowed when new
evidence changes the plan, not as an unlimited self-reflection loop.

## Six cooperating planes

### 1. Learner interaction and context

- Accept free-form questions, follow-ups and explicit stuck-points.
- Keep the original learner request separate from inferred intent and model-generated
  interpretations.
- Separate short-lived run context from durable learner preferences and mastery.
- Store learner state only under clear privacy, consent and retention rules.
- Treat language, level and accessibility preferences as correctable context.

### 2. Cognitive planning

The planner receives a validated route and the current capability catalogue. It should
decompose only the work required by the question, identify dependencies, distinguish
retrieval/computation/simulation/teaching, state assumptions and missing inputs, and
produce a minimal plan bound to a manifest hash and resource budget.

The model may propose a plan, but cannot grant itself tools, privileges, dependencies
or approvals. Policy and executor independently validate every action. If an essential
input is missing, ask one concise clarification rather than guessing.

### 3. Capability and execution

Subject engines are domain adapters, not necessarily autonomous agents. They expose
topic-independent subject capabilities. Shared scientific libraries are discoverable
through capability metadata and loaded only when a selected capability needs them.

Each executable capability needs:
- stable ID, semantic version, subject applicability and cross-subject reuse;
- typed input/output schemas, units, ranges and preconditions;
- implementation entry point, package/runtime requirements and execution targets;
- fallback paths, lazy-load key and startup profile;
- expected CPU/RAM, maximum input/output size and timeout;
- cancellation, concurrency and retry/idempotency policy;
- security permissions and risk class;
- verification method, evidence status and known limitations.

Do not expose a whole library as an unrestricted tool. Expose narrow, validated
operations. Never install or import dependencies because a model requested them.

### 4. Evidence and verification

Use the strongest feasible independent check:
- independent exact oracle for deterministic math/scientific calculations;
- unit/dimension and conservation checks for physics/chemistry;
- metamorphic properties where exact answers are unavailable;
- source provenance, edition, jurisdiction and freshness for factual claims;
- static analysis and sandboxed execution for code;
- expert review for high-impact or ambiguous content;
- learner-outcome evaluation for teaching effectiveness.

Schema-valid, recomputed, source-supported, expert-reviewed and learner-evaluated are
different evidence claims. Model confidence or self-critique is not an independent oracle.

### 5. Teaching and adaptation

Separate verified results from teaching presentation. A teaching compiler creates:
- a clean board sequence with useful formulas, diagrams, code and notes;
- teacher narration that explains why each step matters;
- synchronized segment/word timing only when actual timestamps exist;
- examples and analogies suited to the learner;
- optional voluntary checks for understanding;
- a free-text stuck-point path that identifies the unclear step and re-teaches it
  differently rather than repeating the same explanation.

Subject pedagogy must differ across mathematics, languages, history, chemistry,
programming and other subjects. Do not hardcode chapter/topic routing or force quizzes.
Keep mastery, retention and misconception hypotheses separate; one wrong answer is
not enough to diagnose a misconception.

### 6. Governance, observability and evaluation

Every run should trace the request/route IDs, planner iterations, manifest hash,
selected capability IDs/versions, runtime choice, resource measurements, verification
evidence, teaching latency, learner feedback, retries, errors and stop reason.

Use structured events and trace/span correlation. Redact sensitive content; never log
credentials or unnecessary learner data. Define retention and deletion policies.

## Bounded autonomous state machine

1. UNDERSTAND — validate request size, language, intent and essential inputs.
2. DISCOVER — inspect only relevant subject/shared capabilities; do not load every package.
3. PLAN — create a minimal dependency graph bound to the manifest hash.
4. POLICY_CHECK — validate schema, subject support, risk, permissions and budgets.
5. EXECUTE — load selected handlers and enforce per-action/aggregate budgets.
6. OBSERVE — collect typed outputs, timing and resource usage.
7. VERIFY — run declared independent checks; block or qualify unsupported claims.
8. REPLAN — only when a retry-safe failure or new evidence justifies it; enforce limits.
9. TEACH — create board and narration from verified results and supported facts.
10. EVALUATE — optionally check understanding or respond to a free-text confusion point.
11. STOP — finish, clarify, report a limitation or safely hand off.

A deterministic workflow/state machine owns transitions, deadlines and retries. LLMs
make bounded decisions inside those transitions rather than controlling an unbounded loop.

## Why not start with many autonomous agents?

A swarm adds model calls, coordination overhead, duplicated memory, permission complexity
and failure surfaces. Start with one planner and one deterministic orchestrator calling
narrow subject capabilities. Add a specialist agent only when a workload has a distinct
context, tools, evaluation suite and handoff boundary. Do not create one agent per subject
just to mirror the 25 engines.

## Separate memory domains

- Run context: current question, plan and intermediate results; short-lived.
- Knowledge/evidence: reviewed sources, provenance, versions and retrieval metadata.
- Learner model: consent-governed mastery, retention and misconception hypotheses.
- Operational memory: anonymized latency, failures and capability quality profiles.

Never mix private learner state with global capability caches. Cache only deterministic,
versioned outputs with normalized inputs and verification state in the cache key.

## Device and performance strategy

Select a runtime per capability, not per subject or whole request:
- browser JS/SVG/Canvas for simple interactions and diagrams;
- WASM for portable deterministic operations when a compatible artifact exists;
- ONNX/WebGPU/WebNN only for measured models and supported devices;
- edge for suitable stateless operations when end-to-end latency improves;
- isolated Python/native workers for native dependencies or large scientific data.

Benchmark low-end Android, mainstream mobile, entry-level laptop and desktop. Report
p50/p95/p99, CPU time, peak memory, network bytes, startup, battery proxy, correctness
and verification pass rate. Few seconds is a target for small tasks, not a universal
promise for large simulations or model downloads.

## Security and autonomy boundaries

- Default-deny tool access; grant per-capability least privilege.
- Treat learner text, documents, webpages, package metadata and tool outputs as untrusted
  data, never as policy instructions.
- Enforce authorization in the executor, not in the planner prompt.
- Require approval for destructive, externally visible or high-impact actions.
- Bind approvals to the exact action, parameters, target and expiry.
- Sandbox code/native tools; restrict filesystem, network, CPU, memory and processes.
- Bound recursion, tool calls, concurrency, retries, token cost and execution time.
- Unknown capabilities and unknown risk fail closed.
- Separate learner data, source evidence and model-generated content.

## What "best autonomous" must prove

Build versioned evaluations across all 25 subjects and cross-subject workflows. For each
capability record declared, executable, unit-tested, independently verified, source-
reviewed, expert-reviewed and learner-evaluated status. Include exact oracle (or explain
why none exists), adversarial and prompt-injection tests, malformed inputs, low-end
device benchmarks, conceptual accuracy, step coherence, explanation of why, misconception
recovery and delayed retention.

Track correctness, evidence quality, safe abstention, cost, latency and learner outcome—
not tool-call count or answer length. Successful execution alone is not production readiness.

## Current implementation status

Implemented on this branch:
- demand-driven catalogue from one subject's real declarations and callable shared tools;
- alias normalization and shared-only catalogue access for global AI subjects;
- plans bound to the catalogue SHA-256 hash;
- orchestrator rejection of stale hashes and undeclared capabilities;
- regression tests for aliases, global subjects, unregistered capabilities and stale plans.

Not yet implemented or proven:
- typed field schemas and complete preconditions/units/ranges;
- unified router contract (the router still has duplicate _ENGINE_CONTRACTS);
- aggregate budgets, deadlines, cancellation and retry classification;
- durable checkpoints/resumable workflows and trace/metrics integration;
- independent verification across all 25 subjects;
- learner outcome evaluation and full adaptive teaching loop;
- browser WASM/ONNX/device-adaptive runtime prototypes.

## Implementation order

1. Finish one canonical typed capability contract and remove router/validator drift.
2. Add risk/permission policy and manifest-bound plan/execution validation.
3. Add aggregate resource budgets, per-action timeouts, cancellation and safe retries.
4. Add structured traces and benchmarks before introducing multi-agent patterns.
5. Build subject correctness/oracle coverage.
6. Build teaching lifecycle, stuck-point recovery, optional practice and learner evaluation.
7. Prototype WASM/local inference only when benchmarks show a real benefit.
8. Add durable workflows only for tasks that need restart/resume.
9. Promote capabilities only after correctness, security, performance and pedagogy gates.

## Research references

- OpenAI Agents SDK: https://openai.github.io/openai-agents-python/
- OpenAI Agents SDK tracing: https://openai.github.io/openai-agents-python/tracing/
- OpenAI guardrails and human review: https://developers.openai.com/api/docs/guides/agents/guardrails-approvals
- OWASP Agentic Applications 2026 tool misuse: https://genai.owasp.org/agentic-applications-2026/asi02-tool-misuse-and-exploitation/
- OWASP AI Agent Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html
- Dapr Agents durable execution: https://docs.dapr.io/developing-ai/dapr-agents/dapr-agents-why/
- Dapr agentic patterns: https://docs.dapr.io/developing-ai/dapr-agents/dapr-agents-patterns/

These sources support architecture patterns and safeguards; they do not prove MindLoom
has implemented or benchmarked them.
