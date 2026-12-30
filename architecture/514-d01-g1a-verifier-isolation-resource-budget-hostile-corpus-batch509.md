# D-01 G1-A Verifier Isolation, Resource-Budget Measurement Plan and Hostile-Artifact Corpus Design — Batch 509

**Document ID:** MINDLOOM-ARCH-514  
**Research batch:** 509  
**Status:** IN_RESEARCH / DRAFT — measurement and corpus design; no sandbox or benchmark executed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–513  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 508 defines the verifier threat model. This batch turns its security controls into a measurable isolation profile, resource-budget methodology and safe hostile-artifact corpus specification.

No numerical resource limit is declared production-safe without measuring representative real packages and worst-case parser behavior. The correct sequence is:
1. inventory actual package size and shape;
2. construct benign and adversarial synthetic corpora;
3. measure CPU, memory, wall time and I/O in a controlled environment;
4. choose conservative limits with explicit headroom;
5. verify that limit breaches fail closed without corrupting the report or host.

The corpus must be synthetic and non-secret. It must never contain live credentials, production learner data, malicious executable payloads or real private evidence.

## 2. Verifier isolation profile

### 2.1 Required capabilities

The verifier process should have only:
- read access to a staged immutable package directory;
- write access to a dedicated output directory;
- access to pinned schema/policy bundles;
- a trusted local clock source or explicit UNKNOWN_TIME state;
- read-only public verification keys if signature verification is enabled.

### 2.2 Forbidden capabilities

- outbound network by default;
- repository write credentials;
- GitHub write/dispatch/cancel tokens;
- database write credentials;
- production secrets and environment dumps;
- shell/subprocess execution;
- dynamic imports from artifacts;
- arbitrary filesystem traversal;
- arbitrary package installation;
- host process inspection beyond the minimum runtime telemetry;
- device access, kernel interfaces or privileged container capabilities.

If a provider read-back is required, a separate acquisition service fetches exact allowlisted resources using read-only permissions and stages the returned bytes. The verifier receives those bytes and verifies them offline.

### 2.3 Isolation options

Possible implementation boundaries, selected only after deployment review:
- unprivileged process with strict filesystem permissions;
- container with read-only root filesystem and no network namespace access;
- operating-system sandbox with CPU/memory/file-descriptor limits;
- ephemeral isolated worker with a narrow artifact mount.

No single option is assumed available on the current Render or GitHub environment. The final design must be tested in the actual target runtime.

## 3. Resource dimensions

Measure and bound:

| Dimension | Why it matters | Required metric |
|---|---|---|
| manifest bytes | parser memory and token count | raw bytes |
| artifact count | per-item overhead and scheduling | count |
| single artifact bytes | worst-case parser/decoder input | max bytes |
| aggregate bytes | total memory/disk pressure | total bytes |
| compressed bytes | archive input size | compressed bytes |
| expanded bytes | decompression bomb risk | expanded bytes |
| expansion ratio | CPU/disk amplification | expanded/compressed |
| JSON nesting | parser stack/recursion | max depth |
| JSON token count | CPU/object overhead | token count |
| string/key length | allocation and pathological comparisons | max UTF-8 bytes |
| AST nodes | source parser cost | node count |
| source nesting | parser recursion | maximum nesting |
| external references | network and SSRF surface | count (must be zero inside verifier) |
| CPU time | compute exhaustion | process CPU seconds |
| wall time | hangs/slow provider | elapsed seconds |
| resident memory | OOM risk | peak RSS |
| file descriptors | resource exhaustion | peak open descriptors |
| temporary storage | disk exhaustion | peak bytes |
| report output | output amplification | bytes/checks/findings |
| concurrency | aggregate resource pressure | simultaneous jobs |

## 4. Measurement protocol

### 4.1 Baseline package inventory

Before setting limits:
- collect representative package manifests from actual approved review workflows only;
- measure size distributions by package type;
- identify largest artifact categories;
- record p50, p90, p95, p99 and observed maximum;
- exclude secrets and private payloads from the benchmark copy;
- record source commit and package schema version;
- do not assume historical samples represent future worst cases.

### 4.2 Benchmark environment receipt

Every measurement records:
- operating system and kernel;
- CPU model/quota;
- memory limit;
- storage type and quota;
- runtime/interpreter version;
- verifier build and dependency lock digest;
- schema and policy bundle digests;
- benchmark corpus version;
- cold/warm cache status;
- concurrency level;
- measurement tool/version;
- start/end timestamps and clock source.

### 4.3 Benchmark cases

- small typical package;
- p95 representative package;
- observed maximum package;
- artifact-count-heavy package;
- source-AST-heavy package;
- many-small-files package;
- one-large-file package;
- archive package only if archives are accepted;
- hostile nested JSON;
- malformed input near size limits;
- repeated canonicalization/digest workloads;
- concurrent independent verification jobs.

### 4.4 Limit selection

For each dimension:
- identify observed distribution;
- run controlled stress cases above observed maximum;
- choose limit with operational headroom and resource ceiling;
- document rationale and expected false-rejection rate;
- test limit boundary at limit-1, limit, limit+1;
- set per-job and global concurrency budgets;
- define timeout and cancellation behavior.

No numeric limit is approved until the measurement receipt is reviewed. Avoid arbitrary multipliers without empirical justification.

## 5. Hostile-artifact corpus

The corpus contains deterministic synthetic files only. Every fixture has:
- fixture_id;
- category;
- generator version;
- seed or deterministic input descriptor;
- intended parser behavior;
- expected finding code;
- expected resource boundary;
- expected report status;
- maximum permitted resource use;
- proof that no secret or executable payload is present.

### 5.1 Structural malformed inputs

- invalid UTF-8;
- truncated JSON;
- duplicate object keys;
- deeply nested arrays/objects;
- huge object-key count;
- very long string;
- malformed number;
- non-finite number token;
- unsupported encoding marker;
- unknown schema version;
- invalid extension namespace.

### 5.2 Integrity/provenance mutations

- one-byte artifact mutation;
- wrong byte length;
- wrong digest;
- missing predecessor hash;
- event sequence rollback;
- duplicate artifact ID;
- mismatched source blob SHA;
- mismatched package/approval/action IDs;
- wrong baseline/scope digest;
- test receipt for another SHA;
- redacted artifact without source reference.

### 5.3 Path/archive cases

Archives should remain unsupported by default. If later required, synthetic fixtures may cover:
- absolute paths;
- parent-directory traversal;
- path normalization collisions;
- symlink escape;
- many tiny entries;
- high compression ratio;
- nested archives;
- truncated archive;
- oversized expanded content.

Do not include a working exploit, executable malware, shell script or payload intended to compromise a real host.

### 5.4 Parser/resource stress

- nesting at configured depth boundaries;
- token count at boundary;
- source text near byte limit;
- AST nodes near limit;
- pathological but valid identifier lengths;
- repeated equivalent fields to stress canonicalization;
- many artifact references;
- report finding amplification.

### 5.5 Secret-scanner test data

Use synthetic canary strings that are clearly nonfunctional and cannot authenticate to any provider. Do not use real or once-valid tokens. The fixture should test detection/redaction without teaching the verifier to expose secrets in its own report.

## 6. Network-deny proof

The verifier must not merely promise not to fetch URLs. Its runtime environment must enforce network denial.

Verification protocol:
- run with outbound network disabled at the OS/container boundary;
- instrument attempted socket creation where feasible;
- supply a fixture containing external URLs and verify the verifier records the reference without fetching it;
- confirm DNS lookup is unavailable to the verifier;
- confirm report generation succeeds offline;
- verify no hidden dependency telemetry or update check occurs;
- capture sandbox configuration and runtime evidence.

If any outbound attempt succeeds, the isolation test fails. The provider acquisition service, if separately deployed, must have its own strict host allowlist, response size cap and read-only token.

## 7. Safe failure behavior

| Failure | Required behavior |
|---|---|
| wall timeout | terminate verifier process; mark affected checks NOT_EVALUATED; overall INCOMPLETE |
| memory limit | isolate/terminate process; preserve pre-run package; mark INCOMPLETE |
| parser crash | capture bounded diagnostic; no host crash; affected artifact FAIL/NOT_EVALUATED as policy specifies |
| disk full | stop output; do not overwrite prior verified package; report INCOMPLETE |
| file descriptor exhaustion | fail isolated job; no broad retry loop |
| network attempt | fail isolation test; no provider access |
| corrupted schema bundle | fail before artifact parsing |
| corrupted policy bundle | fail before producing PASS |
| report write interruption | atomic temp-write + finalize; incomplete report never replaces prior complete report |
| cancellation signal | stop at safe boundary; preserve partial diagnostics and mark INCOMPLETE |

## 8. Resource amplification and concurrency control

- Verify one package under a bounded per-job budget.
- Bound total active verifier jobs using measured capacity.
- Apply queue backpressure rather than accepting unbounded work.
- Reserve memory for the host and critical services.
- Do not let a single package consume all worker memory.
- Avoid loading all artifacts into memory simultaneously.
- Stream digest computation.
- Parse structured data only after byte limits pass.
- Bound number of findings and report text length while preserving an overflow summary.
- Keep raw hostile content out of logs.

## 9. Corpus governance

- Corpus version is immutable once used for a validator release.
- Each new finding or parser change adds a reviewed fixture.
- Fixture provenance records why the case exists and the expected result.
- Do not delete a failing fixture to make a release pass; deprecate only with documented rationale.
- Synthetic corpus cannot be represented as real production incident evidence.
- Corpus and expected results are reviewed independently from the validator implementation.
- Keep any external sample licenses and redistribution constraints documented.

## 10. Measurement and isolation findings

- ISO001 — verifier has outbound network access.
- ISO002 — verifier has write access to source/approval/production state.
- ISO003 — verifier can read unnecessary secrets.
- ISO004 — resource limit not configured or not enforced.
- ISO005 — benchmark receipt missing environment details.
- ISO006 — benchmark corpus does not represent actual package shape.
- ISO007 — boundary test at limit-1/limit/limit+1 missing.
- ISO008 — timeout/memory breach leaves a false PASS.
- ISO009 — report output can grow without bound.
- ISO010 — archive/path traversal accepted.
- ISO011 — verifier dependency performs network access.
- ISO012 — synthetic fixture contains functional secret or executable payload.
- ISO013 — concurrency exceeds measured safe budget.
- ISO014 — previous verified output overwritten by partial run.
- ISO015 — hostile artifact can crash the host rather than isolated worker.

## 11. Acceptance criteria

- [ ] Actual package-size inventory exists before numerical limits are approved.
- [ ] Every resource dimension has a measurement and enforcement plan.
- [ ] Benchmark environment receipt is complete.
- [ ] Corpus is synthetic, deterministic and non-secret.
- [ ] Network denial is enforced outside application logic.
- [ ] Verifier has no write credentials or unnecessary secrets.
- [ ] Boundary tests cover limit-1, limit and limit+1.
- [ ] Timeout, OOM and disk-full outcomes cannot produce PASS.
- [ ] Partial output cannot replace a complete verified package.
- [ ] Concurrency limits are based on measured capacity.
- [ ] No sandbox, corpus, benchmark or test execution is created in this batch.

## 12. Current state

- Documentation-only measurement and corpus design.
- No resource limits measured or approved.
- No sandbox, hostile corpus, benchmark or validator was created or run.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 13. Next batch

**Batch 510 — D-01 G1-A Evidence Acquisition Adapter and Read-Only Provider Snapshot Contract.**

- Define how GitHub/CI evidence is acquired outside the isolated verifier.
- Specify provider-origin metadata, pagination/snapshot consistency and rate-limit handling.
- Bind fetched bytes to exact repository/ref/SHA/run identities.
- Prevent acquisition adapters from gaining write or dispatch capabilities.
- Documentation-only; no adapter, token, network request or provider action is created.
