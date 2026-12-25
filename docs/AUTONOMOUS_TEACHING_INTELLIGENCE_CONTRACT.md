# Autonomous Teaching Intelligence — Architecture Contract

**Status:** implementation contract and audit baseline; not a claim that the full system is implemented or validated.

This contract translates the MindLoom autonomous teaching blueprint into testable engineering boundaries. It applies across all 25 subject engines and the shared Global AI layer. Research and evidence review must precede implementation; implementation must be incremental, reversible, and verified against independent evidence.

## 1. Non-negotiable engineering principles

1. **Research before changes.** Inspect current code, dependencies, runtime constraints, licences, security implications, and credible evidence before adding, replacing, or deleting anything. Record why the smallest suitable change is preferred.
2. **No fabricated capability.** A registered subject is not proof of domain expertise. A declared capability is not proof of executable behavior. A successful response shape is not proof of factual accuracy.
3. **No topic hardcoding in engines.** Subject engines own reusable domain operations and reasoning boundaries. Topics, chapters, and questions are runtime inputs or evaluation cases only.
4. **No fake verification.** Never label a structural check, self-critique, prompt assertion, or same-code recomputation as an independent oracle.
5. **Fail closed.** Unknown, disabled, unimplemented, unsafe, over-budget, malformed, or unverified operations must not silently execute or be presented as verified.
6. **No unnecessary dependencies.** Prefer standard-library or existing dependencies; optional heavyweight packages must be lazy, capability-specific, licence-reviewed, and tested on target platforms.
7. **No silent side effects.** Student-controlled actions require consent. No automatic lesson scheduling, external notification, publishing, or persistent profile changes without an explicit user action.
8. **No merge, migration, or production deployment** without explicit approval and a verified preflight.

## 2. Six-layer target architecture

### Layer A — Presentation and multimodal canvas
- Responsive teaching board with accessible text, equations, diagrams, graphs, captions, and audio controls.
- Board text and narration share one canonical lesson-step identity.
- Speech/handwriting synchronization uses word/phrase timing metadata; browser speech synthesis is a fallback, not evidence of precise word timing.
- Captions, playback speed, pause/resume/stop, and reduced-motion controls are learner-controlled.
- Rendering must degrade safely when a browser lacks a voice, math renderer, graph feature, or audio capability.

### Layer B — Pedagogical control and dialogue orchestration
- Select teaching strategy from learner state, task intent, evidence strength, and task complexity.
- Support explanation, worked example, guided practice, retrieval practice, self-explanation, comparison, and transfer prompts.
- Use dynamic example fading: show enough support for novices, then progressively remove scaffolding when evidence supports it.
- Do not reveal a complete practice answer before the learner has had a meaningful attempt, unless the learner explicitly asks to see it or accessibility/safety needs require it.
- Ask one discriminating follow-up when evidence is insufficient; do not infer a misconception from one wrong answer.

### Layer C — Adaptive student model
- Keep separate estimates for current mastery, retention/forgetting, confidence/calibration, misconception hypotheses, and learner preferences.
- Use an interpretable, evidence-backed baseline first (e.g. BKT with forgetting where assumptions fit); evaluate FSRS-style scheduling separately from mastery.
- Do not introduce a neural student model until there is enough consented, representative, leakage-controlled data and a measured benefit over the baseline.
- Record provenance, timestamp, uncertainty, and the evidence behind every learner-state update.
- Guest learning must remain possible without creating a persistent learner profile.

### Layer D — Subject engines and tool orchestration
- The 25 subject engines remain topic-independent.
- Each capability declares exact subject ownership, identifier, version, input schema, output schema, required/optional fields, preconditions, risks, dependency/runtime requirements, timeout/cost budget, and verification class.
- A shared capability catalogue is generated from runtime declarations. Do not maintain a second manually duplicated router contract.
- A planner may propose only capabilities present in the current manifest. The orchestrator rechecks capability, schema, subject, risk, consent, and budget before execution.
- Heavy scientific operations remain isolated server-side; lightweight operations may run client-side only after security and device benchmarks.

### Layer E — Independent quality verification
Every result carries distinct checks, never a single vague “verified” flag:
- `schema_validated`: type/shape/range and resource checks passed.
- `deterministic_oracle_passed`: compared with a separately implemented trusted reference for the relevant domain.
- `metamorphic_checks_passed`: domain-valid invariants passed; this is complementary, not a replacement for an oracle.
- `source_supported`: factual claims are supported by traceable sources; source presence alone does not prove truth.
- `human_reviewed`: a qualified reviewer approved the specific scope/version.
- `learner_outcome_evaluated`: learning impact was measured under a suitable evaluation design.

Release policy must be capability- and risk-specific. A result that has only passed schema checks must never be described as independently fact-checked.

### Layer F — Knowledge, telemetry, and evaluation
- Keep source provenance, version, retrieval timestamp, licence/usage constraints, and claim-level support.
- Use pseudonymous learner telemetry with data minimization, retention limits, access controls, and deletion/export policy.
- Split evaluation by learner, not merely by question, to prevent student leakage.
- Separate product telemetry from research datasets and obtain appropriate consent.

## 3. Canonical capability manifest contract

The manifest is the single runtime source of truth for routing and readiness. Every registered engine must expose a stable, deterministic manifest. A capability record must contain:

| Field | Requirement |
|---|---|
| `subject_id`, `capability_id` | Stable normalized identifiers |
| `version` | Explicit semantic or compatible version |
| `status` | `available`, `disabled`, `build_required`, or `verified`; `verified` is gated |
| `description` | Scope and intended operation |
| `input_schema` | Types, required/optional fields, bounds, units, enums, nested structures |
| `output_schema` | Types, units, error shape, provenance fields |
| `preconditions` | Conditions that must hold before execution |
| `risk_level` | Low/medium/high with rationale |
| `dependencies` | Package/API, version range, licence, platform and lazy-load policy |
| `resource_budget` | Timeout, memory/size bounds, concurrency and external-call budget |
| `verification` | Oracle identity/version, test evidence, source/human requirements |
| `limitations` | Explicit unsupported cases and professional/safety boundaries |

**Important current-code limitation:** the existing `CapabilitySpec` exposes required field names and description/version/state, but does not yet provide the complete typed input/output schema, risk, dependency, budget, or verification metadata above. The shared `EngineRegistry` currently describes only shared arithmetic/symbolic/graph tools; subject engines have their own declarations. Therefore, do not claim that a complete unified manifest already exists. The next implementation must extend existing declarations and derive router contracts from them, rather than creating another independent catalogue.

### Readiness states
- `declared`: capability metadata exists.
- `executable`: a callable handler is registered and contract validation succeeds.
- `tested`: capability-specific positive, negative, boundary, and failure tests pass.
- `oracle_verified`: independent reference checks pass for the declared scope.
- `reviewed`: required domain/human review is recorded.
- `verified`: all gates required for that capability's risk and scope pass.

Never promote all capabilities because a whole-engine smoke test passed. Readiness is per capability and version.

## 4. Router, planner, and orchestrator contracts

### Question Router
- Extract only values explicitly present in the student's question.
- Preserve source spans/provenance for extracted values where practical.
- Normalize aliases through the canonical subject registry.
- Resolve capability and schema from the manifest, not a manually maintained map.
- Validate payload fields and values against the declared schema before returning a route.
- If an essential value is missing, choose a safe conceptual route or ask one concise clarification. Never invent a default physical/scientific value.

### Task Planner
- Accept only a successful validated route and a manifest snapshot/version.
- Produce a bounded ordered plan with purpose, dependencies, expected output, risk, cost, timeout, and stop conditions.
- Distinguish `ready`, `needs_clarification`, `build_required`, `disabled`, and `blocked_by_policy`.
- Planning does not imply execution or capability verification.

### Execution Orchestrator
- Revalidate the plan against the current manifest immediately before execution.
- Enforce per-task and aggregate budgets, timeouts, maximum calls, bounded retries, and cancellation.
- Retry only transient, idempotent operations; never retry deterministic invalid input as if transient.
- Record each tool's version, inputs (with sensitive data minimized), status, duration, and validation evidence.
- Never treat an engine's own `ok=true` as independent correctness.
- Stop when the remaining budget is insufficient or evidence is too weak; return a clear limitation.

## 5. Verification and anti-crutch policy

- Each capability needs its own reference-value and edge-case suite.
- Numerical engines should use an independently implemented reference where possible (e.g. SymPy/SciPy compared against a separately specified calculation or high-precision reference); do not compare a function to itself.
- Add metamorphic properties only where mathematically/domain-valid.
- Source-grounded factual domains need traceable source checks and domain review; arbitrary text fixtures are not authoritative evidence.
- For practice, use hints, partial steps, error-specific probes, and fading support before full answer reveal.
- A single incorrect response is insufficient for a misconception label. Store a hypothesis only after discriminating evidence, with confidence and a path to revise it.
- Lesson quality scoring must be multi-dimensional: factual correctness, reasoning validity, pedagogical sequencing, age/level appropriateness, clarity, accessibility, cultural/linguistic quality, and answerability of practice.
- Model self-evaluation is advisory and cannot be its own sole validator.

## 6. Voice, Bangla, and board synchronization

- Use one canonical step/segment representation for board content, narration, captions, and timing.
- Timing metadata must identify word/phrase offsets and audio timestamps; do not pretend browser speech boundary events are consistently accurate across browsers.
- Bengali text normalization must preserve meaning and handle digits, punctuation, conjuncts, abbreviations, equations, units, and mixed Bangla/English text.
- Mathematical speech requires a dedicated verbalization layer; raw MathML/LaTeX must not be read character-by-character.
- Evaluate pronunciation, prosody, pacing, intelligibility, and synchronization with native-speaker review and browser/device coverage.
- A local/browser fallback must disclose reduced timing or voice quality instead of claiming parity with neural TTS.

## 7. Evaluation and release gates

Required evaluation dimensions:
1. Capability coverage: every registered engine and declared capability is enumerated; no missing or duplicate IDs.
2. Functional correctness: positive, negative, boundary, malformed, timeout, and dependency-failure tests.
3. Independent correctness: reference-oracle and valid metamorphic checks per capability.
4. Pedagogy: answerability, strategy selection, scaffolding, anti-answer-leak, and misconception probe quality.
5. Learner outcomes: unaided mastery, delayed retention (at least one day and one week; longer-term where feasible), near/far transfer, and time-on-task.
6. Calibration/equity: confidence calibration and subgroup error/benefit analysis, including Bangla and English.
7. Reliability/security: rate limits, concurrency, resource exhaustion, prompt injection, privacy, and authorization boundaries.
8. Production readiness: supported Python/Node/browser versions, cold-start and low-end device measurements, rollback and observability.

HSC-aligned tasks are a useful local benchmark slice, not a substitute for broader learner populations or transfer evaluation. Report sample size, split method, uncertainty, and limitations. Never claim learning gains from generated-answer quality alone.

## 8. Implementation sequence and acceptance criteria

### Batch 1 — Manifest and routing foundation
- Inventory every engine's actual declarations and callable handlers.
- Extend existing capability declarations with typed schemas and verification metadata.
- Generate the manifest from runtime declarations.
- Replace the router's duplicate capability contract with manifest-derived data.
- Add tests proving every routed capability exists, subject ownership matches, required fields are complete, and unknown capabilities fail closed.
- Acceptance: no duplicate manually maintained router map; every route resolves against the same manifest version used by the planner.

### Batch 2 — Planner/orchestrator enforcement
- Bind plans to manifest version/hash.
- Add explicit budget, timeout, retry classification, cancellation, and stop reasons.
- Revalidate before execution and preserve audit evidence.
- Acceptance: stale/disabled/over-budget plans are blocked; retry tests prove no repeated non-idempotent side effects.

### Batch 3 — Per-capability independent verification
- Build a coverage matrix from actual manifests.
- Prioritize Mathematics (linear algebra, numerical ODE, symbolic calculus), Statistics (descriptive stats, frequency table, OLS, Pearson, one-sample t-test), Computer Science (Python/SQL static analysis), and evidence-heavy Chemistry/Biology/Astronomy/Physics.
- Add independent oracle references and mark unverified capability scopes honestly.
- Acceptance: no capability becomes `verified` without its own evidence record.

### Batch 4 — Pedagogy and learner model
- Separate mastery from retention and misconception hypotheses.
- Add evidence-backed discriminating probes, strategy selection, dynamic fading, and anti-answer-leak checks.
- Keep guest sessions ephemeral and learner controls explicit.
- Acceptance: no single wrong answer is persisted as a misconception; practice-answer leakage tests pass.

### Batch 5 — Multimodal teaching
- Unify board/audio/caption segments; add word/phrase timestamp path and Bengali math verbalization.
- Benchmark actual browser/device voice behavior and native-speaker quality.
- Acceptance: real audio/browser tests and human language review; mocked adapter tests alone do not establish naturalness.

### Batch 6 — Benchmark, security, and production readiness
- Run learner-level leakage-free benchmarks, delayed retention, transfer, subgroup/calibration audits, adversarial testing, load tests, and rollback drills.
- Acceptance: evidence report contains reproducible commands, environment, sample sizes, failures, and limitations.

## 9. Change discipline

For every batch:
1. Research and inspect before editing.
2. State scope and files expected to change.
3. Implement the smallest coherent vertical slice.
4. Add real tests based on actual behavior and independent references where required.
5. Run targeted tests, full relevant suite, lint/type/build checks as applicable.
6. Review the diff for duplicated logic, fake fixtures, unnecessary dependencies, security regressions, and accidental topic hardcoding.
7. Update this contract and README with verified facts only.
8. Open a reviewable PR. Do not merge, migrate production data, or deploy without explicit approval.

## 10. Known baseline gaps from the current audit

- `GlobalCore.capability_manifest(subject)` now inspects one subject on demand and deliberately does not populate the runtime `_instances` cache. It instantiates a temporary subject engine to read its declarations; capability handlers remain lazy. This is a safe discovery seam, not yet a complete 25-engine aggregate manifest, and module-import side effects/performance still require measurement.
- The router still has a duplicated `_ENGINE_CONTRACTS` map and `_ALLOWED_SUBJECTS` list. The planner now consumes the demand-driven catalogue and binds plans to its hash; the orchestrator rechecks that hash and rejects undeclared or route-mismatched plans. Aggregate budgets, per-capability timeouts, cancellation, and bounded retry classification remain unimplemented. Current CI run #2355 on head `5e59a3161e068989a546314c58f1797e5875ae16` passed `unit-tests` and `web-build`; `topic-benchmark` was skipped.

- `question_router.py` contains a large hand-maintained `_ENGINE_CONTRACTS` map separate from subject-engine declarations.
- `DemandDrivenSubjectEngine.capability_manifest()` now exposes declared required field names alongside capability ID, state, version and description. It still does not expose full typed schemas, risk, dependencies, budget, or verification evidence.
- `EngineRegistry` currently describes shared arithmetic, symbolic mathematics, and graph tools; it does not represent all subject-engine capabilities.
- `TaskPlanner` now discovers candidate names from the demand-driven catalogue, rejects undeclared requested capabilities, and binds plans to `manifest_hash` and `manifest_schema_version`. It still relies on route fields for intent/candidate selection and does not yet emit full dependency, risk, cost, timeout, or stop-condition plans.
- `ExecutionOrchestrator` now accepts the planner's exact plan, rechecks subject/question/action/candidate consistency and the current manifest hash, and executes only the planned executable capabilities. It validates output shape/release policy. General aggregate budgets, per-tool deadlines, cancellation, retry classification, and durable checkpointing are still absent.
- Current cross-subject execution tests demonstrate callable paths and input fixtures, not full factual expertise or independent correctness for every capability.
- Current voice tests validate adapter/state contracts; they do not prove natural Bengali prosody or reliable word-level synchronization across real browsers.
- Current learner analytics must not be described as a validated long-term mastery/retention model without evidence and a persistent-state/privacy review.

These are explicit gaps to close, not reasons to create parallel placeholder frameworks.


---

## Current source disposition — 2026-12-25

**Current source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.  
The normative requirements above remain in force. The implementation notes in earlier sections are historical snapshots unless they match this current disposition.

| Contract area | Current source evidence | Remaining gap |
|---|---|---|
| 25 topic-independent subject engines | GlobalCore registers 25 lazy factories | Registration is not broad expertise, full route reachability or production deployment |
| Capability inventory | 27 direct declarations plus 31 cross-discipline helper declarations are documented as 58 IDs | Execution matrix records 55 deterministic calls; exact manifest/test parity must be generated |
| Planner binding | API now passes the TaskPlanner plan to ExecutionOrchestrator; plan is checked against route/candidate consistency | Manifest binding/version and full typed schema parity need continued verification |
| Router/validator single source | QuestionRouter and EngineOutputValidator still maintain separate contract/allowlist data | Canonical manifest must replace duplicate maps without weakening fail-closed behavior |
| Resource budgets | No complete aggregate CPU/memory/time/cost budget is enforced by the orchestrator | Per-action deadline, aggregate deadline, cancellation, concurrency and retry classification |
| Independent verification | Selected numerical recomputation paths exist | Independent oracle/reference coverage is incomplete across capabilities |
| Teaching sequence | write/pronounce/explain sequence and provider source-word mapping exist | Exact word-to-grapheme/semantic board-event mapping is not proven |
| Voice | Edge-TTS, Piper and opt-in Gemini TTS paths exist | Poll quota collision, in-process job execution, hard cancellation, output/storage bounds and natural prosody remain open |
| Learner intelligence | pyBKT adapter and River ADWIN helper exist | No validated production BKT+FSRS loop; FSRS integration not found; consented outcome evaluation required |
| Browser adaptive runtime | Next.js/React and KaTeX teaching UI exist | No proven WASM/ONNX device-adaptive capability runtime |

The previous CI run number/head recorded in the historical section belongs to its original branch snapshot. It must not be reused as current CI evidence. For any release claim, inspect the GitHub Actions run whose head SHA exactly matches the candidate commit.

See architecture documents 154–159 for the latest source-grounded voice, capability-release, deployment and documentation-drift audits.


## Current voice and board synchronization evidence (2026-12-25)

The current source contains provider word-boundary alignment (Edge TTS), Piper phoneme/sample alignment, source-span mapping, UTF-16 offset conversion and word-timed captions. The remaining gap is not the absence of word timestamps: it is the missing semantic mapping from each spoken word/token to a grapheme-safe board fragment. The current board reveals a write string proportionally across a combined pronounce+explain segment.

The contract must additionally require:
- Unicode grapheme-cluster-safe Bangla reveal;
- normalization that preserves Bengali combining marks and virama;
- language-aware symbol pronunciation;
- explicit mixed-language voice policy;
- progressive board animation even when audio is unavailable;
- real provider/browser timing acceptance tests and human-rated teacher prosody evaluation.

See architecture/169 for the current implementation audit. Do not claim full word-to-board synchronization until these acceptance gates pass.
