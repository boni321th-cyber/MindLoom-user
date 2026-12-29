# D-01 Initial Shadow/Canary Candidate Selection, Risk Ordering and Rollback Drill Protocol — Batch 401

**Document ID:** MINDLOOM-ARCH-406  
**Research batch:** 401  
**Status:** IN_RESEARCH / DRAFT — rollout selection and rollback protocol; no capability activation  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 390, 397–405  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

This batch defines a safe first rollout path after D-01 contracts are implemented and approved. It does not authorize shadow execution, canary traffic, activation or deployment.

Three distinct stages must not be conflated:

1. **Static shadow:** compare a generated contract registry against source declarations. No handler, model import, provider, database or production request is executed.
2. **Isolated execution shadow:** execute selected handlers only in a disposable, deterministic test environment with synthetic fixtures and no learner data or production credentials. Results are not shown to learners.
3. **Production canary:** expose a time-limited, explicitly selected subset of real traffic to an approved contract version, with a control group, measurable stop conditions and a tested rollback.

The first isolated candidates should be chosen for deterministic semantics, small dependency surface, low consequence of error, bounded output and independently checkable results—not simply because they are easy to call.

**Provisional first isolated cohort (after all entry gates):**
- `ict.base_conversion`
- `music.midi_pitch_frequency`
- `physics.linear_kinematics` (second wave, after unit/assumption review)

No identity is currently eligible. All remain R0 / NOT_READY under Document 405. No canary candidate is approved in this batch.

## 2. Rollout vocabulary and invariants

| Stage | Executes handler? | Uses production learner traffic? | Learner-visible result? |
|---|---:|---:|---:|
| Static shadow | no | no | no |
| Schema shadow | no | no | no |
| Isolated execution shadow | yes, isolated | no | no |
| Production canary | yes | limited, approved | only under display policy |
| Full active | yes | normal traffic | only under display policy |

Invariants:
- A shadow flag is not permission to bypass the contract gate.
- A route-disposition value (LS/SIO) does not grant execution permission.
- A canary is a release experiment, not a substitute for correctness, security or resource tests.
- Every request pins one immutable contract/registry/runtime version.
- One canary rollout at a time for this capability system; overlapping cohorts complicate attribution and rollback.
- No capability can be enabled by a subject-wide wildcard or an LLM-selected flag.
- A fail-closed result must not be converted to a general LLM final calculation.

Google's SRE guidance defines canarying as a partial, time-limited release evaluated against a control, and recommends choosing population/duration deliberately; it also warns that simultaneous canaries increase operational complexity and signal contamination. MindLoom should apply those principles only after its pre-production gates pass. [Google SRE Workbook](https://sre.google/workbook/canarying-releases/).

## 3. Candidate selection model

### 3.1 Hard eligibility gates

A capability is excluded from the first cohort if any item is true:
- G0 identity/handler provenance unresolved;
- G1 strict input model or cross-field semantics incomplete;
- G2 registry route, authorization or direct-call enforcement incomplete;
- G3 CPU/memory/wall-time/output budget unmeasured or unenforced;
- G4 output success/error union or truncation semantics incomplete;
- G5 required independent oracle unavailable;
- G6 display/fallback policy ambiguous;
- G7 parser/native-library/security boundary unresolved;
- G8 telemetry, kill switch, cancellation or rollback untested;
- G9 exact contract version lacks owner approval.

For the first isolated execution shadow, G0–G4 and G7 are mandatory; G5 must be sufficient to compare every fixture independently; G6 and G8 must be in place even though outputs are not learner-visible. G9 is required before any production canary. If owner approval is not granted for isolated execution, the work remains static/schema-only.

### 3.2 Risk dimensions

Each candidate receives a written assessment across these dimensions:

| Dimension | Lower risk | Higher risk |
|---|---|---|
| Consequence | educational deterministic conversion | safety, clinical, legal, financial or high-impact interpretation |
| Semantics | exact finite mapping/formula | ambiguous domain conventions or hidden assumptions |
| Dependencies | stdlib, no external side effects | native/scientific packages, network, DB, provider |
| Input grammar | typed scalars/enums with tight bounds | free-form parser, arbitrary expression, nested unbounded data |
| Output amplification | fixed/small scalar result | large matrices, graphs, long text or unbounded findings |
| Oracle | independent exact integer/rational reference | same implementation, model self-check or unavailable source |
| Route parity | one canonical registry path | static allowlist mismatch or direct bypass |
| Operational risk | bounded, cancellable, idempotent | long-running, non-idempotent, difficult cancellation |
| Evidence burden | mathematical convention explicit | authoritative source or qualified human review required |

Do not compress this assessment into a single numeric score unless the weights and thresholds are validated against incident and test data. A weighted score can hide a single fatal blocker; hard gates always take precedence.

## 4. Provisional candidate ordering

This is a shortlist for future isolated testing, not an activation list.

| Rank | Identity | Why it is a candidate | Required proof before isolated shadow | Current status |
|---:|---|---|---|---|
| 1 | `ict.base_conversion` | exact integer/string conversion; standard-library profile; independent oracle is straightforward | strict base/digit grammar, sign/zero/leading-zero policy, byte/output bounds, round-trip and boundary fixtures, route/output parity | R0 NOT_READY |
| 2 | `music.midi_pitch_frequency` | deterministic scalar formula; small output; convention can be explicit | A4=440 Hz or approved tuning reference, MIDI range/float tolerance, negative/fractional note policy, independent formula fixtures | R0 NOT_READY |
| 3 | `physics.linear_kinematics` | deterministic equations with a clear educational use case | typed units, constant-acceleration assumption, sign/zero-time rules, dimensional checks, independent Fraction/Decimal fixtures | R0 NOT_READY |
| 4 | `ict.truth_table` | finite deterministic enumeration | operator/arity grammar, variable cap, row cap, deterministic ordering and independent exhaustive oracle | R0 NOT_READY |
| 5 | `mathematics.linear_equation` | high learner value and deterministic expected result | bounded grammar, symbolic dependency isolation, exact root substitution/completeness oracle, no untrusted eval | R0 NOT_READY |
| 6 | `geography.great_circle_distance` | well-defined formula if spherical assumptions are explicit | radius/datum convention, antimeridian/pole fixtures, bearing normalization and independent geodesic reference | R0 NOT_READY |

The first two are preferred only after their exact schemas and handler implementations are freshly inspected. If either requires unbounded parsing, unmeasured native dependencies or unapproved coercion, it is removed from the cohort. The next candidate is not automatically promoted; it must pass the same gates.

### 4.1 Explicit exclusions from first cohort

- `chemistry.chemical_equilibrium`: remains BLOCKED pending mechanism/species/solver range/resource review.
- `statistics.probability_distribution` and `statistics.hypothesis_test`: remain BLOCKED pending family-specific schema, assumptions and oracle coverage.
- `computer_science.python_static_analysis`: remains BLOCKED pending parser isolation, pre-parse resource controls and false-positive/negative review; educational static analysis must not be called security certification.
- `health_sports_science.weekly_training_load_summary`: remains BLOCKED pending safety review.
- `engineering.*`, `law.*`, `health_sports_science.*`, `psychology.*`: not first-cohort candidates because elevated domain review and/or professional-scope restrictions are required.
- `global.graph_engine`: remains BLOCKED until the parse/evaluate security boundary is resolved.
- `global.symbolic_math`: defer until root completeness and independent substitution verification exist.
- `global.safe_arithmetic`: defer as a verified-result pilot because its current recomputation is I1 same-implementation, not an independent oracle.
- All inherited retrieval identities: not execution-shadow candidates; first close source provenance, freshness, access control and claim-alignment policy.

## 5. Static shadow protocol

Static shadow is allowed only as report generation after implementation approval; it must not import application modules or invoke handlers.

1. Pin application commit, root Git tree, parser version, schema version and registry generator build.
2. Verify every source blob hash in the source manifest.
3. Generate canonical 111-identity inventory and model/policy/handler references.
4. Compare against the manually reviewed identity register.
5. Compare route, validator, admission, verification and display projections.
6. Emit explicit unresolved/unsupported findings; never silently omit.
7. Re-run from a clean process and require deterministic semantic projection and digest.
8. Publish the report atomically only after the complete run passes integrity checks.
9. Mark all identities non-executable; the report cannot modify runtime flags.

Static shadow pass criteria:
- 111/111 identities exactly once;
- zero unknown/missing/duplicate IDs;
- every required source/model/policy ref resolved or explicitly unresolved;
- no unclassified records;
- exact parity report generated;
- no application import or handler execution;
- deterministic repeated output.

## 6. Isolated execution shadow protocol

### 6.1 Environment

- Disposable isolated runner/container with no production credentials, learner records, network egress or writable shared application state.
- Pinned Python/runtime/dependency lock and OS image digest.
- CPU, memory, wall-clock, output-byte and process-count limits.
- No automatic retries for non-idempotent operations.
- No provider calls, database writes, external source retrieval or persistence.
- Synthetic fixtures must be derived from reviewed oracle vectors, not invented as passing evidence.
- Every execution is linked to a contract snapshot and immutable verification receipt.

### 6.2 Comparison

For every fixture:
- validate input against the exact model;
- record normalized input digest without retaining raw sensitive input;
- run the handler once;
- validate output schema and semantic invariants;
- run the independently implemented oracle;
- compare exact values or a justified tolerance;
- verify output budget and completeness;
- classify PASS/FAIL/INDETERMINATE;
- preserve the failing input class and source span without leaking learner data.

No handler self-reported `ok=true`, same-executor recomputation or model-generated explanation can count as the independent oracle.

### 6.3 Stop conditions

Stop the entire cohort immediately on:
- any oracle mismatch outside approved tolerance;
- any invalid output schema or impossible semantic invariant;
- resource-budget breach, runaway memory or timeout;
- unexpected import, network, filesystem or database access;
- missing/incorrect receipt binding;
- nondeterministic result where deterministic output is required;
- cancellation failure or process that survives its deadline;
- output truncation not marked partial;
- route/registry/runtime digest mismatch.

A single contract-specific failure blocks that contract. A shared runtime/security defect blocks every identity that depends on the affected component. Do not over-disable unrelated contracts without dependency evidence.

## 7. Canary admission and progression

A production canary is a separate decision. It requires:
- all G0–G9 gates passed for the exact identity/version;
- successful isolated execution shadow and load/resource tests;
- explicit owner approval naming identity, contract version, runtime build, target cohort, duration, success criteria and rollback owner;
- a control cohort running the previously approved behavior;
- privacy-safe, attributable telemetry;
- a tested per-contract kill switch;
- a tested rollback to a compatible registry/runtime snapshot;
- no unresolved high-severity incident.

Progression is manual and evidence-gated:
1. canary starts at the smallest operationally meaningful cohort; do not pick a percentage before baseline volume and statistical detectability are known;
2. observe for a predeclared duration and sufficient request count;
3. compare canary/control error rate, latency, resource use, output verification, fallback frequency and learner-impact signals;
4. hold if confidence is insufficient;
5. promote only after every predeclared metric passes;
6. change one contract at a time; no concurrent unrelated canary.

No automatic percentage increase is permitted in V1. Google SRE notes that canary size/duration must be selected based on service velocity and representative populations; the control/canary comparison must be meaningful. [Google SRE Workbook](https://sre.google/workbook/canarying-releases/).

## 8. Feature flag and targeting policy

A per-identity flag may be used as a release control, but it must not become an authorization mechanism.

Required evaluation result:
- flag key;
- contract identity and version;
- registry snapshot digest;
- environment;
- evaluated value;
- reason/resolution metadata;
- evaluation timestamp;
- configuration version;
- policy/owner approval reference.

Rules:
- default is false when provider/config is missing or evaluation errors;
- unknown identity is false;
- no global "enable all" flag;
- flag state cannot override BLOCKED, expired evidence, failed verification, missing authorization or resource admission;
- use a pseudonymous stable cohort key only if deterministic cohort assignment is needed;
- do not send names, email addresses, learner content or sensitive attributes to a flag provider;
- configuration updates must be versioned and auditable;
- in-flight requests remain pinned to the original decision/snapshot; new flag state applies only to new requests.

OpenFeature describes feature flags as dynamic controls that can support internal testing, gradual canary rollout and safe degradation; its evaluation context guidance also warns about PII. MindLoom should use these concepts without assuming a particular provider or adding a new service. [OpenFeature introduction](https://openfeature.dev/docs/reference/intro/), [evaluation context](https://openfeature.dev/docs/reference/concepts/evaluation-context/).

## 9. Observability and evidence record

Every run should record bounded, privacy-reviewed attributes:
- contract_id/version;
- subject_id and capability_id;
- registry snapshot digest;
- runtime build/service version;
- environment and rollout stage;
- feature-flag resolution reason;
- input/output schema versions;
- verification receipt ID/status;
- display decision;
- output completeness;
- latency, CPU/memory peak, serialized output bytes;
- retry/cancellation/timeout state;
- fallback reason code;
- cohort assignment (pseudonymous);
- error/finding codes.

Never log raw learner payloads, source text or credentials by default. A digest of low-entropy input can still be guessable; use a keyed, privacy-reviewed digest if correlation is essential. OpenTelemetry's resource conventions define service.version as the exact artifact version and support environment/resource attribution; use a consistent version/build identity rather than an informal deployment label. [OpenTelemetry resource conventions](https://opentelemetry.io/docs/specs/semconv/resource/).

## 10. Rollback and kill-switch drill

Rollback must be rehearsed before canary. The drill uses a disposable environment and synthetic requests.

### 10.1 Drill scenarios

| Drill | Injected condition | Expected behavior |
|---|---|---|
| RB01 | per-identity flag changed to false | new requests fail closed; no handler call |
| RB02 | registry snapshot digest changes mid-flight | in-flight plan rejected as stale or completes only under its pinned snapshot; no silent snapshot swap |
| RB03 | worker has stale configuration | worker reports mismatch and refuses execution |
| RB04 | output verification fails after handler completes | result withheld; receipt records failure |
| RB05 | kill switch activated during long-running handler | cancellation signal delivered; process terminates within approved deadline |
| RB06 | provider/config service unavailable | safe default false; no implicit enablement |
| RB07 | rollback to prior runtime build | prior compatible registry/runtime pair restored atomically |
| RB08 | cached result from revoked contract | cache invalidated or result withheld at display boundary |
| RB09 | canary cohort assignment unavailable | request remains on approved control path |
| RB10 | shared dependency/security defect discovered | all dependent identities disabled; unrelated identities remain available only if dependency graph proves isolation |

### 10.2 Rollback invariants

- Stop admitting new requests before changing the active snapshot.
- Revoke display eligibility immediately for failed/revoked contract versions.
- Cancel in-flight work where safe; do not pretend cancellation succeeded without worker acknowledgement.
- Preserve immutable receipts for incident analysis, but redact or avoid raw learner data.
- Restore a known-compatible pair of runtime build and registry snapshot; do not roll back only one side.
- Flush or generation-invalidate cache entries bound to the revoked snapshot.
- Confirm all workers converge to the rollback generation.
- Re-run health and smoke checks before resuming traffic.
- Do not automatically retry failed non-idempotent operations.

### 10.3 Drill pass criteria

All ten scenarios must pass, including worker acknowledgement, stale-plan rejection, output withholding and cache invalidation. A manual flag flip without proof that every worker and display path obeyed it is not a successful rollback drill.

## 11. Canary stop/rollback conditions

Immediate rollback:
- any correctness mismatch or false verified label;
- privacy/security incident;
- unauthorized handler execution;
- contract/registry/runtime digest mismatch;
- failed cancellation or unbounded resource consumption;
- output displayed despite WITHHOLD/HUMAN_REVIEW;
- data corruption or unintended persistence.

Pause and investigate:
- latency/error/resource metrics exceed the predeclared baseline envelope;
- fallback/unavailability rate increases;
- canary/control divergence is statistically inconclusive;
- sample count is too small;
- source/dependency/evidence version changes during the rollout.

Numerical thresholds are deliberately UNSET. They must be set from a measured baseline, service SLO and risk class before canary—not invented in architecture prose.

## 12. Findings and decisions

| ID | Severity | Finding / decision |
|---|---|---|
| CAN401-01 | BLOCKER | no candidate has proven G0–G9; canary cohort remains empty |
| CAN401-02 | HIGH | LS/SIO route disposition is not execution permission |
| CAN401-03 | HIGH | same-implementation arithmetic verification cannot support A1 pilot |
| CAN401-04 | HIGH | feature flag cannot replace authorization, contract or admission gates |
| CAN401-05 | HIGH | canary thresholds cannot be set without baseline traffic/resource evidence |
| CAN401-06 | HIGH | rollback must restore a compatible registry/runtime pair and converge all workers |
| CAN401-07 | HIGH | display revocation and cache invalidation are part of rollback, not optional UI cleanup |
| CAN401-08 | MEDIUM | rollout telemetry needs exact build/contract identity but must avoid learner PII |

## 13. Acceptance gates

- [ ] Static shadow is strictly non-executing.
- [ ] Isolated shadow uses synthetic fixtures, independent oracle and no production credentials/data.
- [ ] First candidate shortlist is ranked by hard gates and risk dimensions.
- [ ] All candidates remain NOT_READY until G0–G9 are evidenced.
- [ ] No canary cohort is active or approved.
- [ ] Feature flags default false and cannot override policy.
- [ ] One canary at a time, with control cohort and predeclared duration/metrics.
- [ ] Canary thresholds are measured and approved, not guessed.
- [ ] Rollback drill covers all RB01–RB10 scenarios.
- [ ] Rollback restores matching runtime/registry snapshot and invalidates caches.
- [ ] Verification/display failures withhold output immediately.
- [ ] Telemetry binds contract and build versions without raw learner payloads.
- [ ] No capability activation, merge or deployment occurred.

## 14. Status and next batch

D-01 remains PENDING. A provisional first isolated-test shortlist is documented, but no identity has passed the entry gates. The production canary cohort remains empty. Numerical rollout thresholds remain unmeasured and unset.

No source, models, validators, tests, dependencies, feature flags, API, database, migration, PR, merge, capability activation or deployment changed.

**Next Batch 402 — D-01 Per-Identity Evidence Ledger Schema, Gate State Machine and Expiry/Revocation Propagation.**

- Define exact evidence artifacts for G0–G9 and their authoritative owners.
- Specify gate states UNKNOWN/PENDING/PASS/FAIL/EXPIRED/REVOKED and transition constraints.
- Bind each proof to contract, registry, runtime, dependency and evidence version.
- Define freshness, supersession and revocation propagation across dependent identities.
- Documentation-only; no runtime or activation changes.
