# D-01 Graph Benchmark Baseline Risk Review, Gate Sequencing and Approval Checklist — Batch 442

**Document ID:** MINDLOOM-ARCH-447  
**Research batch:** 442  
**Status:** IN_RESEARCH / DRAFT — pre-implementation risk review; no implementation authorized  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 431–446  
**Decision:** D-01 graph architecture and first implementation stage PENDING owner approval

---

## 1. Executive result

The graph research is now sufficiently detailed to identify the correct implementation order, but not to claim that graph is production-ready.

The critical issue is not simply that the graph renderer is missing. The current path can:
- accept a graph draw when the optional validator is unavailable;
- continue AI lesson generation after graph execution failure;
- return model-generated graph text without verified geometry;
- expose graph-engine data separately from the persisted lesson;
- send no structured graph geometry to the current Next.js renderer;
- sample a fixed 240 points without proving visual adequacy;
- miss discontinuities between sample points;
- round x/y values to four decimals, collapsing narrow domains and erasing small amplitudes;
- execute in the API process without graph-specific time/concurrency/memory limits.

The deployment constraint is equally important: Render Free has no separate background-worker service, has a 512 MB / 0.1 CPU envelope, spins down when idle, and Render states Free instances are not intended for production. The graph capability must therefore be designed as a bounded, optional in-process/browser feature or use a separately approved compute service. A free Render worker cannot be assumed.

**Recommended implementation sequence:** fail-closed safety first; then parser/domain proof; then independent numerical oracle and precision; then canonical payload/API persistence; then browser SVG/timeline; then resource benchmark and CI; only then consider release readiness.

No code, test, dependency, benchmark, workflow, worker, migration, PR, merge or deployment is authorized by this batch.

## 2. Consolidated risk register

| ID | Risk | Severity | Current evidence | Required gate |
|---|---|---|---|---|
| RISK442-01 | Missing graph validator treated as acceptance | CRITICAL | AIEngine._normalize accepts when _clean_expr is None | G1 fail-closed |
| RISK442-02 | AI generation continues after graph execution failure | CRITICAL | API route only special-cases no_matching_capability | G1 fail-closed |
| RISK442-03 | Raw learner expression reaches SymPy parse_expr/lambdify path | HIGH | current graph_spec string cleaner + parse_expr/lambdify | G2 safe AST |
| RISK442-04 | No full-domain continuity proof | CRITICAL | finite 240-point sampling; no pole segmentation | G2 domain proof |
| RISK442-05 | Four-decimal x/y sample loss | HIGH | narrow x intervals can duplicate; small y values can flatten | G3 numeric policy |
| RISK442-06 | Root/feature correctness unverified | HIGH | approximate nroots + fixed imaginary threshold | G3 independent oracle |
| RISK442-07 | Graph geometry not in persisted lesson | HIGH | engine_execution separate; DB persists lesson only | G4 Lesson v2 |
| RISK442-08 | Current browser renders graph content as text | HIGH | Next.js boardMarkup uses text pre for graph | G5 SVG |
| RISK442-09 | No graph-specific resource budget | HIGH | synchronous handler; no graph semaphore/deadline | G6 runtime budget |
| RISK442-10 | Fixed 240 samples under-resolve high frequency | HIGH | sin(100*x) over [-5,5] ~1.5 intervals/cycle | G6 sampling guard |
| RISK442-11 | Render Free cannot host separate worker | HIGH | free service type and resource limitations | G6 deployment choice |
| RISK442-12 | JSONB payload size limit | MEDIUM | lesson_content pg_column_size <=262144 | G4 payload budget |
| RISK442-13 | No reproducible graph benchmark | MEDIUM | no graph harness/artifact | G7 benchmark |
| RISK442-14 | Existing optional dependency group over-bundled for graph | MEDIUM | science-core includes unrelated SciPy/Pint/Pymunk/Z3 | G6 dependency choice |

## 3. Dependency readiness decision table

The graph capability must report readiness based on all required stages, not package discovery alone.

| Runtime state | Expected readiness | Graph draw allowed? | Benchmark interpretation |
|---|---|---:|---|
| Base-only; NumPy absent; SymPy absent | UNAVAILABLE | no | expected fail-closed behavior |
| NumPy present; SymPy absent | UNAVAILABLE | no | partial dependency state |
| SymPy present; NumPy absent | UNAVAILABLE | no | partial dependency state |
| Both present, validator missing | UNAVAILABLE | no | critical fail-closed test |
| Both present, domain analyzer missing | UNAVAILABLE | no | safety contract incomplete |
| Both present, output verifier missing | UNAVAILABLE | no | no correctness proof |
| All dependencies present, contract hash mismatch | UNAVAILABLE | no | incompatible runtime |
| All stages ready, real graph passes oracle | READY | yes | valid benchmark workload |
| Graph execution times out or exceeds budget | FAILED/UNAVAILABLE | no | bounded failure case |
| Graph renderer unavailable | DEGRADED_TEXT_ONLY | no graph type | text-only fallback case |

A package import success is necessary but not sufficient. A graph must pass validator, domain proof, numerical verification, output schema and renderer readiness.

## 4. Required fail-closed behavior before any graph UI work

The first safety change must ensure:
- if the graph expression validator is unavailable, a graph draw is rejected;
- if graph execution is unavailable or fails, the API does not ask the model to invent a replacement graph;
- if the graph output validator rejects the payload, no graph draw is accepted;
- if geometry is missing, the lesson uses explicit text-only degradation or a structured graph-unavailable result;
- no lesson is labelled as graph-executed unless a validated graph asset exists;
- the failure reason is recorded in a bounded execution receipt;
- the API liveness endpoint remains independent from graph capability readiness.

This is a separate correctness gate from rendering. A beautiful SVG cannot compensate for a false-success backend.

## 5. Implementation gate sequence

### G0 — Architecture approval

Required decisions:
- GraphLesson v1 schema and Lesson v2 envelope;
- strict continuous-domain v1 versus segmented graph v2;
- full-precision sample policy;
- dependency-light versus minimal NumPy/SymPy implementation;
- native React SVG renderer;
- free-tier availability/degradation behavior.

No code changes before the architecture choices are approved.

### G1 — Fail-closed request and capability readiness

Scope:
- remove the missing-validator-as-acceptance behavior;
- prevent AI graph generation after failed graph execution;
- add explicit graph capability readiness/failure states;
- add tests for base-only and partial dependency environments;
- preserve text-only lesson generation where safe.

Exit evidence:
- base-only request cannot produce a graph draw;
- missing validator cannot accept graph expression;
- execution failure cannot become synthetic graph success;
- current non-graph lessons remain unchanged.

### G2 — Safe grammar and domain proof

Scope:
- bounded dependency-independent AST parser;
- strict equation prefix and identifier semantics;
- interval/domain analysis;
- denominator/tan pole detection;
- sqrt/log/negative-power domain checks;
- resource limits on AST and proof operations;
- explicit error states.

Exit evidence:
- grammar gold corpus passes;
- domain proof corpus has zero unsafe acceptance;
- raw learner text never reaches parse_expr/lambdify;
- uncertain domain returns UNVERIFIED.

### G3 — Numeric correctness and independent oracle

Scope:
- full-precision x/y samples;
- strict numeric type/finite/monotonic/bounds validation;
- independent scalar sample evaluator;
- exact rational/Sturm polynomial root oracle;
- vertex/intercept checks;
- measured cross-platform tolerance.

Exit evidence:
- every successful graph has all 240 samples checked;
- root/feature set matches independent oracle for supported degree;
- narrow x domains remain strictly increasing;
- small-amplitude functions do not flatten;
- no under-specified numeric tolerance.

### G4 — Canonical payload, API and persistence

Scope:
- GraphLesson v1 asset with one copy of samples;
- Lesson v2 envelope and stable graph/state references;
- graph geometry owned by engine, narration overlay keyed by graph step IDs;
- API serialization and JSONB persistence;
- measured payload size with headroom below 262,144 bytes;
- legacy lesson-v1 adapter.

Exit evidence:
- response and persisted lesson have identical canonical visual data;
- no duplicate full arrays in engine_execution;
- all graph/state references resolve;
- reload preserves the same graph hash.

### G5 — Browser renderer and timeline

Scope:
- native React SVG renderer;
- numeric arrays only, no expression evaluation;
- axes, curve, points, labels and accessible fallback;
- graph state advances with lesson/audio step ID;
- mobile/desktop layout and interaction tests;
- text-only fallback when renderer unsupported.

Exit evidence:
- real API GraphLesson v1 payload renders in the current Next.js app;
- previous/next/audio seek selects the correct graph state;
- malformed/missing graph data never displays a false graph;
- no external CDN dependency is required for the active renderer.

### G6 — Resource, sampling and free-tier viability

Scope:
- compare stdlib versus minimal NumPy/SymPy implementation;
- cold/warm import and RSS;
- CPU/memory constrained benchmark;
- graph concurrency/admission;
- fixed 240 sample adequacy or adaptive sampler;
- fail-fast overload behavior;
- Render Free capability/degradation policy.

Exit evidence:
- measured CPU/RSS/time budget;
- graph concurrency derived from measurements;
- no health starvation or OOM;
- sampling adequacy proven or request rejected;
- no free Render worker assumed.

### G7 — Benchmark, CI and release evidence

Scope:
- GraphBenchmarkArtifact v1;
- PR correctness smoke;
- scheduled/manual controlled benchmark;
- constrained Linux simulation;
- release receipt with source/runtime/dependency/corpus/oracle/renderer hashes;
- advisory performance regression policy until baseline matures.

Exit evidence:
- all correctness gates pass;
- unsafe_acceptance=0;
- all required benchmark fields exist;
- CI artifacts are reproducible and secret-free;
- environment compatibility is proven.

### G8 — Staging and production release

Requires separate explicit deployment approval. No production deployment is part of this architecture sequence.

## 6. Recommended first implementation stage

Do not start with the SVG renderer, adaptive sampler or worker. They depend on a trustworthy graph contract.

The smallest safe first implementation batch should be:

1. add a deterministic fail-closed regression test for missing graph validator;
2. add a regression test proving graph execution failure cannot produce a graph draw through AI generation;
3. implement the minimal readiness/failure state contract;
4. preserve non-graph lesson behavior;
5. verify base-only, NumPy-only, SymPy-only and both-present dependency cases;
6. make no frontend or schema migration change in this first batch.

This is the highest-risk safety fix and has a narrow review surface. The bounded parser/domain implementation follows as a separate batch with the independent oracle.

The benchmark harness should not be built before the graph contract is safe enough to benchmark. A baseline run may measure the current implementation for diagnostics, but it must be labelled NOT_PROVEN and cannot become a release performance baseline.

## 7. Approval checklist for first implementation

The following approvals are distinct. Approval for one does not imply the others.

### A. Source/test implementation
- [ ] Permission to modify only graph validator/AI normalization/API failure handling.
- [ ] Permission to add real regression tests for fail-open and API continuation.
- [ ] No dependency changes.
- [ ] No frontend changes.
- [ ] No database migrations.
- [ ] No deployment.

### B. Parser/domain implementation
- [ ] Approve bounded AST grammar.
- [ ] Approve strict continuous-domain v1.
- [ ] Approve exact rational interval and polynomial proof limits.
- [ ] Approve error/readiness states.
- [ ] Approve independent oracle code and reviewed gold corpus.

### C. Numeric/payload implementation
- [ ] Approve full-precision float64 samples.
- [ ] Approve GraphLesson v1 / Lesson v2.
- [ ] Approve stable IDs and hash boundaries.
- [ ] Approve JSONB size budget.
- [ ] Approve legacy compatibility behavior.

### D. Frontend implementation
- [ ] Approve native React SVG.
- [ ] Approve graph state/audio timeline binding.
- [ ] Approve text-only fallback behavior.
- [ ] Approve desktop/mobile E2E tests.

### E. Dependency/runtime/CI
- [ ] Approve dependency-light vs NumPy/SymPy comparison.
- [ ] Approve benchmark script and artifact schema.
- [ ] Approve CI workflow changes.
- [ ] Approve CPU/RSS constrained simulation.
- [ ] Approve graph concurrency threshold after measurement.

### F. Deployment
- [ ] Approve a designated staging Render service.
- [ ] Approve staging resource measurements.
- [ ] Approve production deployment only after all release gates pass.

No checkbox is considered approved by this document. The user must explicitly authorize the specific stage.

## 8. No-go conditions

Do not implement or deploy graph capability as READY if any of these remain:
- validator unavailable can still accept graph expressions;
- AI can invent a graph after execution failure;
- raw learner text is passed into parse_expr/lambdify without the validated AST boundary;
- domain proof can miss known poles between samples;
- x samples are not strictly increasing;
- y samples are rounded into a materially different function;
- root completeness is claimed without independent oracle;
- graph arrays are absent or not persisted;
- frontend renders expression text as if it were a graph;
- sample adequacy is not checked;
- CPU/memory/concurrency limits are guessed;
- Render Free worker is assumed;
- payload exceeds the JSONB limit;
- graph readiness is inferred only from installed packages.

## 9. Final risk priority

| Priority | Work item | Why first |
|---|---|---|
| P0 | Fail-closed validator and API continuation | prevents false graph success immediately |
| P1 | Safe grammar + domain proof | prevents unsafe/incorrect expression evaluation |
| P2 | Independent numeric/root oracle + full precision | proves the graph values |
| P3 | Canonical payload/API persistence | preserves verified geometry |
| P4 | Native SVG + lesson/audio timeline | delivers the graph to the learner |
| P5 | Resource/sampling benchmark | proves free-tier viability |
| P6 | CI release receipt + staging | proves repeatability before release |

## 10. Status and next batch

The architecture sequence and approval boundary are explicit. The graph capability remains NOT READY and NOT PROVEN. The first implementation should be the narrow fail-closed safety batch, but it has not been authorized.

**Next Batch 443 — D-01 Graph First-Stage Fail-Closed Test Design and Source Change Scope.**

- Translate G1 into exact source-level test cases and expected API outcomes.
- Map each test to the current AIEngine normalization and API execution-failure branch.
- Define minimal source change boundaries and regression protection for non-graph lessons.
- Keep the implementation unstarted until explicit approval.
- Documentation-only; no source, tests, dependencies, frontend, CI, migration or deployment changes.
