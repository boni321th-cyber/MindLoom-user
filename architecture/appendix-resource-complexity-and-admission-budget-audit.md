# Resource, Complexity and Admission-Budget Audit — 58 Capabilities

**Document ID:** MINDLOOM-ARCH-APPX-RESOURCE  
**Research appendix:** B — supporting resource/admission evidence  
**Status:** IN_RESEARCH / DRAFT — source audit and proposed budgets only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive finding

The repository has meaningful per-handler bounds, but no complete central resource-admission contract:
- capability_catalog reports resource_profile=unmeasured and timeout_policy=not_enforced;
- DemandDrivenSubjectEngine invokes handlers synchronously without per-handler timeout, CPU, memory or cancellation enforcement;
- GlobalCore.route and ExecutionOrchestrator execute synchronously;
- EngineRegistry checks required field presence, not payload bytes, schema types or resource admission;
- multiple handlers have useful input bounds, but some numeric parameters and aggregate memory remain unbounded.

B0–B1 inline execution is only a target after measurement. B2/B3 remain blocked on the current Render Free API runtime until a hard-bounded execution environment exists.

## 2. Runtime control findings

The lazy loader reduces import cost, but does not bound execution. The handler runs outside the engine lock, which avoids holding the lock during computation but permits concurrent handler calls. No timeout/cancellation argument is passed. Cancelling an HTTP request or coroutine does not prove that a CPU-bound thread or native extension stopped.

Every active capability needs:
- max_input_bytes, max_output_bytes;
- max_items, max_nested_depth, max_string_chars;
- max_numeric_magnitude and precision policy;
- cpu_budget_ms, wall_timeout_ms, memory_budget_bytes;
- concurrency_class, max_inflight and cancellation behavior;
- dependency cold-start cost, complexity estimate and measured p50/p95/p99;
- explicit admission-denied status.

Do not publish numeric budgets as measured until tested on the target deployment profile.

## 3. Existing source bounds and resource gaps

### 3.1 Fourteen earlier engine modules

| Capability group | Existing source bounds | Main resource gap |
|---|---|---|
| Astronomy Kepler | positive finite semi-major axis and central mass | no magnitude ceiling; overflow checked only after calculation |
| Bangla/English text profile | max 20,000 chars; optional spaCy model name max 80 | cold model load/memory not profiled |
| Biology DNA sequence | max 2,000,000 chars; alphabet A/C/G/T/N | linear scan, but 2M chars is costly on 0.1 CPU |
| Chemistry molecule analysis | SMILES max 10,000 chars | RDKit parser CPU/RSS and molecule complexity not bounded |
| Chemistry reaction balance | max 24 formulas; formula max 120 chars; nesting depth 32; atom multiplier 100,000 | SymPy nullspace matrix cost and coefficient growth; no hard timeout |
| Chemistry equilibrium | allowlisted mechanism; positive finite temperature/pressure | composition string/species count not capped; Cantera solve CPU/RSS/time not measured |
| Economics market/elasticity | finite values and sign/denominator checks | no numeric magnitude/precision ceilings |
| Electronics Ohm's law | exactly two of three values must be non-null; finite values | manifest says all three required but null semantics absent; no magnitude ceiling |
| Geography distance | coordinate bounds [-90,90], [-180,180] | B0 constant-time |
| Geography polygon area | 3–10,000 vertices | O(n) work and materialization; no byte cap/self-intersection policy |
| ICT base conversion | input text max 4,096 chars | large integer conversion cost; needs digit/base limits |
| ICT truth table | fixed small Boolean table | B0 |
| ICT Boolean expression | max 160 chars; AST max 128 nodes; max 8 variables (256 rows) | good bounds, no central deadline |
| Mathematics polynomial solve | equation max 160 chars; AST max 128 nodes; degree ≤4; literal magnitude ≤10^9; ≤4 roots | SymPy solve can still be heavy; enforce wall-time/CPU budget |
| Music MIDI pitch | MIDI note 0–127; positive finite tuning | tuning has no upper bound; ensure result finite |
| Physics projectile/kinematics/work | finite values; projectile angle 0–90 and physical sign checks | numeric magnitudes lack ceilings |
| Statistics descriptive/frequency/Pearson | numeric arrays max 100,000 | sorting O(n log n), others O(n); high memory/CPU at max |
| Statistics one-sample t-test | sample max 100,000; directly calls SciPy | SciPy call not independently cancellable by generic request timeout |
| Statistics probability distribution | allowlisted distribution/operation; argument array max 10,000 | SciPy is the implementation; n/M/N integer parameters have no explicit upper bound |
| Statistics hypothesis test | samples up to 100,000; groups max 100; tables up to 100x100 | capability manifest only requires test; conditional schemas are incomplete |

### 3.2 Eleven shared-registration subjects — 31 capabilities

| Capability group | Existing source bounds | Complexity / concern |
|---|---|---|
| Accounting ratios, depreciation, cash conversion | finite values and denominator checks | B0 arithmetic, but no magnitude/precision ceiling |
| Arts contrast/HSL | fixed-length hex RGB strings | B0 |
| Arts palette audit | 1–50 foreground colours | O(n), small; cap serialized output |
| Business break-even/unit economics/inventory | finite values and denominator checks | B0, no magnitude ceiling |
| Business DCF | 1–200 cash flows; rate [0,5] | O(n), floating overflow needs handling |
| Engineering axial/thermal/beam | finite inputs and physical positivity checks | B0 arithmetic; no magnitude ceiling; real design use must be blocked |
| Health session RPE | 1–500 sessions; duration ≤1,440 min; RPE 0–10 | O(n), output size bounded by input |
| Health weekly load | exactly 7 values | B0 |
| History chronology | 1–500 events; bounded strings; ISO dates | sort O(n log n), duplicate-date check appears O(n²) |
| History date interval | fixed ISO dates | B0 |
| Law citation completeness | bounded strings, fixed field count | B0; authoritative lookup is separate |
| Law IRAC | 4 text fields max 5,000 chars each | O(total text); cap total serialized bytes |
| Philosophy argument structure | 1–50 premises, each max 2,000 chars | O(total text) |
| Philosophy truth table | max 8 variables (256 rows) | exponential but bounded |
| Philosophy argument validity | 1–10 premises, each max 500 chars; max 8 variables | bounded truth-table enumeration |
| Politics D'Hondt | 1–100 parties; 1–10,000 seats | O(parties × seats), up to 1M comparisons; potentially B2 on Free CPU |
| Politics largest remainder | 1–100 parties; 1–10,000 seats | O(parties log parties + seats) |
| Politics voter turnout | nonnegative integer consistency | no upper bound on counts |
| Psychology Likert | 1–200 items; scale width ≤20 | O(n), bounded |
| Psychology Cronbach alpha | 2–10,000 respondents × 2–200 items | up to 2M cells and column arrays; significant memory, B2 candidate |
| Psychology z-score | 2–10,000 values | O(n), bounded |
| Sociology crosstab | 1–10,000 records | unique category cardinality/output not separately capped |
| Sociology Shannon | 1–1,000 categories | O(n), bounded |
| Sociology Gini | 2–100,000 values | O(n log n) sort; B1/B2 depending on measurement |

## 4. Shared source-memory risk

SourceGroundedSubjectEngine currently allows:
- up to 1,000 passages per ingestion call;
- up to 200,000 characters per passage;
- up to 1,000 extracted pages, also up to 200,000 characters each;
- no clearly enforced aggregate character/byte cap across all passages per engine instance;
- no per-subject aggregate memory budget;
- retrieval tokenizes in-memory passage bodies, scans the corpus, then sorts candidates.

The theoretical per-engine ceiling implied by per-item limits is 200 million characters before Python object/regex overhead. This is not a measured safe allocation. Multiple instantiated engines could multiply the exposure. Shared SQLite RAG has a separate disk/DB profile.

Required controls after approval:
- aggregate per-subject and per-process byte caps;
- ingestion batch byte cap;
- bounded tokenization and retrieval corpus;
- candidate cap before sorting;
- eviction/persistence policy;
- memory admission before storing passages/pages;
- avoid retaining large passage bodies in every subject engine.

## 5. Resource classes

| Class | Workload | Current recommendation |
|---|---|---|
| B0 | Scalar arithmetic, fixed Boolean tables, short text | Candidate inline after p95/p99 measurement |
| B1 | Bounded lists/sorts, small polygons, a few thousand values | Inline only with strict input/concurrency limits |
| B2 | Large arrays/matrices, Cantera/RDKit cold loads, high-seat allocation, large model loads | Defer/offline or isolated worker |
| B3 | Untrusted parser/code/document/OCR/embedding or hard-isolation workload | Block until isolated execution and OS quotas exist |

B2/B3 must not be downgraded to B0 because one sample test passes.

## 6. Admission sequence

Before loading a lazy handler:
1. resolve canonical ID and contract digest;
2. validate typed input and serialized byte size;
3. estimate item count and algorithmic complexity;
4. check resource class and per-process inflight tokens;
5. check user/tenant quota and request deadline;
6. reject/defer if capacity is unavailable;
7. only then import optional dependency and execute;
8. measure wall time, CPU, peak RSS and output size;
9. release tokens and record bounded metrics.

Client-supplied resource estimates are never trusted.

## 7. Hard timeout and cancellation

- Async wait timeout does not necessarily stop a running thread/native extension.
- Thread future timeout is not a hard CPU/memory boundary.
- B2/B3 require a separate process/container/worker with hard wall time, CPU, RSS, filesystem and network policy.
- B0/B1 use bounded inputs and cooperative deadline checks where possible; document non-interruptible native operations.
- Do not claim cancellation succeeded until worker/process termination is confirmed.
- Do not run a potentially stuck scientific solver in the API process on current Render Free.

## 8. Measurement protocol

Per capability:
- 30 repeated warm runs for representative B0/B1 vectors;
- cold import/model initialization measured separately;
- p50/p95/p99 wall time and CPU time;
- peak RSS before/after;
- input/output serialized bytes;
- scaling at 1x, 2x, 4x and max declared input;
- concurrency at 1, 2, 4 and approved class limit;
- worst-case/adversarial input;
- timeout recovery and memory after repeated calls.

Thirty runs are only a screening sample, not a statistically strong tail-latency SLO. Production SLOs need longer distributions and confidence intervals in the target runtime.

## 9. Highest-priority gaps

1. SourceGroundedSubjectEngine aggregate memory has no global cap.
2. Statistics probability_distribution accepts very large integer parameters; constrain n/M/N and support.
3. Cronbach alpha may materialize 2M cells; B2 candidate.
4. D'Hondt may perform 1M quotient comparisons; B2 or lower seat cap.
5. Cantera composition length/species count and solve time are not bounded.
6. RDKit parser CPU/RSS and molecule complexity are not measured.
7. Several astronomy/economics/electronics/music/engineering inputs have no explicit magnitude ceilings.
8. Python AST is bounded to 100k chars/20k nodes but has no hard timeout.
9. Geography polygon accepts 10k vertices; no byte cap/self-intersection policy.
10. EngineRegistry, GlobalCore and ExecutionOrchestrator have no resource-class concurrency admission.

## 10. $0 runtime policy

On the current single-instance Render Free profile:
- B0: candidate inline after measurement;
- B1: strict small limits and low concurrency;
- B2: disabled/deferred until an isolated worker is approved and available;
- B3: disabled until isolated parsing/code execution and OS quotas are proven.

HTTP rate limiting does not replace per-capability CPU/RSS/concurrency admission. Do not promise 10,000 active AI/tool executions.

## 11. Status

**IN_RESEARCH / DRAFT.** This is a source-based resource audit; no benchmark was run and no numeric CPU/RSS/timeout budget is claimed as measured. Source-level input bounds are not proof of runtime safety.

No source code, test, dependency, database, migration, API, branch merge or deployment changed. This appendix consolidates research findings; it does not authorize implementation.

**Use:** Supports B0–B3 admission and resilience decisions; it is not a separately numbered batch.
