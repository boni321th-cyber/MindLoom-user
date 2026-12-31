# Adaptive Capability Runtime: Feasibility and Benchmark Contract

## Status

Research and architecture contract only. This document does not claim that the runtime,
device detection, WASM components, local inference, or performance targets are implemented.
No new dependency is added by this batch.

## Product requirement

MindLoom should make a broad catalogue of useful subject libraries and tools available
without loading or executing all of them for every question. For each learner request,
the system should select the smallest safe capability path that meets the correctness,
teaching, privacy, device, latency, and resource requirements.

The product target is one consistent learning experience across phones, tablets, laptops,
and desktops—not identical execution speed or identical hardware requirements.

A universal "finish every task in a few seconds" guarantee is not technically credible.
Simple routing, cached work, elementary symbolic calculations, and small diagrams can
have short latency budgets. Large molecular simulations, complex proofs, high-resolution
rendering, and model downloads need explicit limits, progress, or asynchronous completion.

## Repository baseline inspected for this batch

The following facts were confirmed on branch
`architecture/autonomous-teaching-contract-batch`:

- `requirements.txt` contains only FastAPI, Pydantic, Groq, python-dotenv, and Uvicorn.
- Twenty optional requirement groups exist under `requirements-optional/`; they are not
  installed by the Render blueprint's base API install command.
- `src/engines/library_readiness.py` describes 20 optional groups and uses
  `importlib.util.find_spec` to report module discoverability without importing package code.
- Its status is explicitly `inventory_only`. Discoverability does not prove that native
  dependencies load, an adapter calls the library, model/data files exist, a licence is
  approved, or a capability is correct.
- The existing catalogue documents Python packages, browser tools, external services,
  system executables, and subject mappings. The present frontend has Next.js/React and
  KaTeX; it does not yet contain a complete scientific browser runtime.
- The shared `EngineRegistry` currently registers three callable shared capabilities:
  safe arithmetic, symbolic math, and graph generation. This is not a unified registry
  of every optional package or every subject-engine operation.
- The planner and orchestrator now consume the canonical capability catalogue and bind
  each plan to its manifest hash. Subject handlers enforce JSON input/output bounds and
  process-local concurrency, but aggregate resource budgets, hard per-capability deadlines,
  cancellation propagation, CPU/RAM metering and isolated execution are not yet enforced.

This baseline is a source inspection, not an installed-package inventory or device
benchmark. Do not infer runtime availability from requirement manifests.

## Design: Adaptive Capability Runtime (ACR)

ACR is a proposed execution policy layer, not another subject engine. It coordinates
existing subject engines and shared capabilities.

### 1. Capability catalogue, not package catalogue alone

Each executable capability should declare:

- stable capability ID and semantic version;
- subject applicability and cross-subject reuse;
- typed input/output schema, units, bounds, preconditions, and output size limits;
- implementation/provider and exact package/module entry point;
- supported execution targets: browser JS, browser WASM, device accelerator,
  edge runtime, or isolated Python worker;
- lazy-load key and package-group identifier;
- licence/provenance review state;
- security classification and required sandbox permissions;
- expected cold-start, warm latency, CPU, memory, network and output-size budgets;
- timeout, cancellation, retry safety/idempotency and concurrency limits;
- verification method and evidence status;
- pedagogical affordances (plot, diagram, code trace, audio, structured steps).

A package being present in an optional manifest must not automatically make every
function in that package executable. Only a tested adapter with a validated contract
can become a callable capability.

### 2. Device-aware execution tiers

Use capability-specific fallback, not a rigid sequence that runs every tier.

| Tier | Runtime | Appropriate work | Fallback |
|---|---|---|---|
| A | Browser-native JS, SVG, Canvas, Web Audio | small arithmetic, board rendering, simple graphs, UI interactions | browser WASM or API |
| B | Browser WASM | portable deterministic computation, parsers, selected numerical/data tools | API/worker |
| C | Device acceleration (WebGPU/WebNN) | eligible model inference, parallel visual/scientific work | WASM CPU or remote |
| D | Edge runtime | small stateless routing, validation, cache lookups, suitable WASM components | regional/backend API |
| E | Isolated Python/native worker | RDKit, Cantera, GIS, large numerical work, model inference, rendering | queue/progress or safe reduced method |

Capability policy chooses one primary target and only the minimum required fallback.
Do not initialize GPU/WASM workers merely to discover whether a simple JavaScript answer
would suffice. Detect support lazily and cache the result for the session with a short,
versioned compatibility record.

### 3. Selection objective

The planner should optimize a constrained objective, not simply choose the fastest option:

1. hard constraints: schema, safety, licence, supported input, permission, correctness gate;
2. minimize expected end-to-end latency and CPU/RAM/network cost;
3. minimize startup and bundle cost;
4. prefer local execution for privacy and offline use when it is genuinely suitable;
5. use a more expensive route only when it materially improves correctness, coverage,
   or teaching quality.

If no candidate meets the hard constraints, fail closed or explain the limitation.
Never downgrade verification silently to meet a latency target.

### 4. Execution lifecycle

1. Normalize learner request and validated route.
2. Discover candidate capabilities from the runtime manifest.
3. Validate capability schemas and prerequisites.
4. Estimate cost from measured profiles for this input-size/device class.
5. Select a minimal plan and record the manifest version/hash.
6. Load only the selected module/component; enforce input/output and resource limits.
7. Execute with deadline, cancellation token, bounded concurrency and classified retry.
8. Verify with an independent oracle, metamorphic property, unit/dimension check,
   trusted source, or an explicitly weaker evidence class.
9. Produce a structured teaching result: board objects, spoken explanation, source/
   verification evidence, and learner follow-up affordances.
10. Record anonymized operational metrics; learner mastery data remains governed by
    consent, privacy, retention and access policy.

A retry is allowed only for transient, retry-safe operations. Never retry arbitrary
student code or a non-idempotent external action blindly.


### Demand-driven capability catalogue (initial implementation)

`src/engines/capability_catalog.py` now aggregates one explicitly requested subject's
actual `capability_manifest()` declarations with the callable shared capabilities in
`EngineRegistry`. Subject declarations are cached per subject, shared entries come from
the runtime registry, and optional scientific packages are not imported during catalogue
construction. The catalogue returns a stable SHA-256 manifest hash and includes each subject capability's
canonical resource profile. QuestionRouter uses it to select declared capabilities,
TaskPlanner binds the plan to its manifest hash, and ExecutionOrchestrator rechecks that
hash before execution. Field types and measured CPU/RAM profiles remain incomplete; hard
timeouts and cancellation are not enforced. The resource profile currently bounds JSON
input/output size, nesting, node count, string length, and process-local concurrency.

## Runtime admission implementation update (2026-12-31)

Both subject `CapabilitySpec` and shared `EngineCapability` now carry the same canonical `CapabilityResourceProfile`. The default
profile limits JSON input to 64 KiB, 16,384 nodes, 16 nesting levels and 16,000
characters per string; JSON output is limited to 256 KiB, 32,768 nodes, 20 nesting
levels and 65,536 characters per string. Non-JSON values, non-finite floats, oversized
payloads and excessive nesting fail before a lazy handler is loaded.

`DemandDrivenSubjectEngine.execute` and `EngineRegistry.execute` share a process-wide
six-slot semaphore and each apply a per-capability semaphore (default two concurrent
executions), with a short bounded admission wait. Both profiles are exposed through the canonical capability manifest and therefore
included in the capability catalogue hash. This is process-local admission;
it is not a distributed quota or a hard CPU/memory sandbox. The same admission primitives now wrap both `DemandDrivenSubjectEngine` subject handlers and callable entries in the shared `EngineRegistry`. This is process-local; it is not a distributed quota or a hard CPU/memory sandbox.

**Still not implemented:** hard execution deadlines, cooperative cancellation tokens,
process isolation for untrusted/native code, measured CPU/RSS budgets, and aggregate
cross-capability cost planning. A synchronous Python handler cannot be safely killed
by a thread timeout; do not claim a hard timeout until the selected execution target
supports cancellation or process termination. These remain explicit ACR gaps.

## Offline resource evidence harness

`benchmarks/measure_capability_resources.py` runs the real 58-capability execution
matrix, independent-oracle tests and shared `EngineRegistry` tests while measuring
per-call wall time, process CPU time, Python allocation peak/retained deltas, JSON
input/output sizes, execution status and the canonical resource profile. The report
compares measured subject/shared capability coverage with the live registries and
lists any unmeasured entries.

The opt-in `Capability resource profile` workflow uploads
`capability-resource-profile.json` when manually dispatched or when a commit to a
`work/**` branch contains `[run-resource-profile]`. It uses real test/evaluation
inputs and does not seed or mutate the persistent knowledge base. `tracemalloc`
does not include native C allocations (for example, NumPy/SciPy/RDKit internals);
these measurements are evidence for profile calibration, not a hard RSS/CPU limit
and not permission to auto-change runtime limits.


## Technology assessment

### WebAssembly Component Model and WASI

**Candidate: high priority for a later prototype.** WASM can package selected
portable capabilities with a narrow interface and sandbox boundary. The Component
Model/WIT can define typed interfaces across implementation languages. WASI 0.3
adds async functions, streams and futures at the component interface, but guest
toolchain/runtime support must be verified for the chosen language and deployment.

Do not assume an arbitrary Python scientific package can be compiled to a small,
fast browser component. Native dependencies, filesystem, threads, BLAS, data files,
and package ecosystem compatibility are substantial constraints. Start with a
small deterministic Rust/C capability or an already-supported WASM artifact.

Official references:
- https://component-model.bytecodealliance.org/
- https://component-model.bytecodealliance.org/design/async.html
- https://wasi.dev/releases/wasi-p3

### ONNX Runtime Web

**Candidate: targeted local inference prototype.** ONNX Runtime Web offers WASM
CPU execution and optional WebGPU/WebNN/WebGL execution providers. A small intent
classifier or language-independent helper may be suitable; a generative teacher
model is a separate and much larger evaluation. Browser execution must have a
WASM fallback and model download must be explicit, cached, versioned and size-aware.

Measure actual model download, initialization, warm inference, memory, battery/CPU,
and Bangla/code-mixed quality. GPU support does not imply every operator is supported
by every provider.

Official references:
- https://onnxruntime.ai/docs/tutorials/web/
- https://onnxruntime.ai/docs/tutorials/web/performance-diagnosis.html
- https://onnxruntime.ai/docs/tutorials/web/env-flags-and-session-options.html

### IREE + MLIR

**Candidate: research/compile pipeline, not an immediate dependency.** IREE provides
an MLIR-based compiler/runtime aimed at server, mobile and edge targets. Its published
support matrix includes multiple CPU/accelerator targets and lists WebAssembly and
WebGPU support as experimental. Evaluate only after a real model/capability needs
ahead-of-time compilation; it is not a general Python-library loader.

Official reference: https://iree.dev/

### DuckDB-Wasm + Apache Arrow

**Candidate: useful for data-heavy subjects.** DuckDB-Wasm can run analytical SQL
inside the browser and exchange columnar data through Arrow. Parquet range reads can
reduce transfer when the HTTP path supports byte-range access. The documented default
is single-threaded; multithreading remains experimental and browser memory limits apply.
Use it for suitable learner-owned/statistical datasets, not for every question.

Official reference: https://duckdb.org/docs/clients/wasm/overview

### WebGPU and WebNN

**Candidate: optional acceleration only.** WebGPU can accelerate supported browser
compute and visualization; WebNN can target supported CPU/GPU/NPU backends. Browser,
OS, driver, model-operator and security availability vary. Keep a tested CPU/WASM
fallback. Do not make a GPU mandatory for basic teaching.

Official references:
- https://onnxruntime.ai/docs/tutorials/web/ep-webgpu.html
- https://onnxruntime.ai/docs/tutorials/web/ep-webnn.html

### BitNet / low-bit local LLM inference

**Candidate: experimental model track.** Microsoft's bitnet.cpp reports optimized
CPU/GPU inference for supported 1-bit/1.58-bit models and publishes architecture-
specific benchmarks. These figures are vendor/project benchmarks, not expected
MindLoom performance. Evaluate tokenizer, language coverage, Bangla fluency,
mathematical reliability, tool use, memory, thermal behavior, and licence before
considering deployment. Do not replace the existing provider based on tokens/second.

Official reference: https://github.com/microsoft/BitNet

## Performance contract and benchmark protocol

### Metrics

Measure each capability separately and end-to-end:

- cold start, warm start, p50/p95/p99 latency;
- CPU time (not only wall-clock), peak resident memory, browser heap;
- network bytes, model/package download size, JS/WASM bundle size;
- energy/battery proxy where available, thermal throttling on mobile;
- correctness, verification pass rate, abstention rate and failure class;
- first useful teaching content time, full lesson completion time;
- output stability across repeated runs and supported device/browser combinations.

Never publish a latency claim without naming device class, browser/runtime version,
input size, warm/cold state, repetitions, and percentile.

### Workload set

Use deterministic, topic-independent capability workloads—not hardcoded curriculum
topics inside engines. Include:

- symbolic algebra and equation verification;
- numerical array and ODE workload at several input sizes;
- unit/dimension validation;
- a small statistics query and a larger tabular query;
- molecular descriptor calculation with a fixed reviewed structure;
- geographic geometry operation with a fixed public test fixture;
- audio feature extraction on a small licensed fixture;
- browser graph/diagram render;
- small ONNX inference with a pinned model;
- cancellation, timeout, malformed input, memory pressure and unavailable accelerator.

Every benchmark fixture must have an independent expected result or explicit reason
why no exact oracle exists. Fixtures are test inputs, not engine topic registries.

### Device matrix

At minimum, test:
- low-end Android phone, CPU-only path;
- mid-range Android phone;
- entry-level laptop CPU;
- mainstream laptop with supported GPU;
- desktop with GPU.

Record actual hardware and browser versions. A desktop result cannot stand in for
mobile evidence. Include at least one slow-network and offline run.

### Comparison matrix

Run the same workload through:
1. browser-native implementation;
2. browser WASM implementation where a real compatible artifact exists;
3. optional Python worker adapter;
4. accelerator path only on supported hardware.

Compare identical outputs and oracle checks. A route wins only if it satisfies
correctness and safety gates and improves a declared resource/latency objective.
Do not compare different algorithms or precision levels without documenting them.

### Initial SLO hypotheses (not yet achieved)

- lightweight route/capability selection: p95 <= 150 ms excluding remote model calls;
- cached deterministic result: p95 <= 100 ms;
- simple local calculation: p95 <= 500 ms;
- first useful lesson content: p95 <= 4 s under a named network/model configuration.

These are targets for measurement, not promises. Heavy simulations and remote model
responses need workload-specific SLOs and progress/cancellation behavior.

## Security and correctness constraints

- WASM is a sandbox boundary, not a complete security policy. Restrict imports,
  filesystem, network, clocks, random sources, memory, fuel/time and host calls.
- Browser local execution must not expose secrets or privileged API credentials.
- Python/native scientific libraries stay in isolated workers with process/container
  limits; never import all optional packages in the public API process.
- Validate inputs before dispatch and outputs before display.
- Use package lockfiles and pinned, reviewed worker images; scan licences and
  vulnerabilities. Avoid dynamic package installation from learner prompts.
- Cache only deterministic results with a key containing capability version,
  normalized input, relevant parameters, data/model version and verification status.
- Do not reuse personalized/learner-sensitive outputs across users.
- An unverified result must never be labelled verified.

## Implementation sequence

### Batch A — inventory and contract (this batch)
- Confirm current optional groups and existing lazy readiness behavior.
- Define the ACR design, target tiers, benchmark metrics and evidence requirements.
- Add no heavy runtime dependency.

### Batch B — executable capability metadata
- Extend actual callable capability declarations with execution target, resource
  limits, load key, idempotency, timeout and verification metadata.
- Do not claim all 25 engines are deeply implemented.
- Keep one canonical declaration source; avoid a parallel hand-maintained catalogue.

### Batch C — cost-aware planner and orchestrator
- Derive candidate plans from the demand-driven catalogue.
- Bind plans to the catalogue SHA-256 hash and reject stale plans at execution.
- Continue replacing the router's duplicate capability contract with typed declarations.
- Enforce aggregate budget, per-action timeout, cancellation and retry classification.
- Reject unsupported device/runtime paths before loading a dependency.

### Batch D — measured prototypes
- Prototype one small WASM capability and one browser ONNX helper only if a real
  product capability justifies them.
- Add DuckDB-Wasm only for an evidenced data-analysis use case.
- Compare with current Python/browser paths on the device matrix.

### Batch E — production decision
- Promote only adapters that pass correctness, security, licence, compatibility,
  resource and teaching-quality gates.
- Keep heavy optional packages in isolated workers and keep the base API lightweight.

## Acceptance criteria

- No optional library is imported at API startup merely because it is listed.
- A request loads only capabilities in its validated execution plan.
- The selected execution target has a documented fallback or explicit unsupported state.
- Every capability exposes measurable resource and verification metadata.
- Budget exhaustion, timeout, cancellation, malformed input and unavailable runtime
  fail safely and are covered by tests.
- Benchmarks report correctness alongside latency and resource usage.
- No claim of universal few-second execution or universal hardware acceleration is made.
