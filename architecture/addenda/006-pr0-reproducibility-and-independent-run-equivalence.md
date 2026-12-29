# PR0 Reproducibility and Independent Run Equivalence — Supplementary Research Addendum 006

**Document ID:** MINDLOOM-ARCH-ADD-006  
**Classification:** Supplementary research addendum 006; does not advance the batch sequence  
**Status:** IN_RESEARCH / DRAFT — reproducibility contract; no lockfile, parser or CI changes  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Related scope:** PR0 source inventory, evidence graph, report integrity and security architecture.

---

## 1. Executive result

PR0 should aim for reproducible canonical inventory output from a fixed source snapshot and a fixed parser contract. It should not claim that every execution receipt or CI artifact is byte-identical: timestamps, runner identity, elapsed time and publication events are inherently run-specific and belong in the separate receipt.

The reproducibility target is:

**same immutable source snapshot + same parser contract + same declared deterministic inputs → same canonical inventory projection bytes and digest.**

The first implementation must run the full source manifest every time. Incremental cache reuse is excluded until clean-run equivalence is demonstrated.

Reproducible Builds guidance emphasizes that reproducibility depends on a specified environment, including tools and versions, OS/architecture where relevant, locale, timezone, working directory and environment variables. SOURCE_DATE_EPOCH exists to prevent wall-clock timestamps from contaminating deterministic outputs. See:
- https://reproducible-builds.org/docs/perimeter/
- https://reproducible-builds.org/specs/source-date-epoch/

## 2. Reproducibility envelope

Every canonical report is determined by the tuple:

- immutable Git commit SHA and root tree SHA;
- exact source manifest and test-source-set digests;
- raw blob bytes and Git object format;
- exact Python implementation/version/build and AST grammar;
- parser source/build digest;
- candidate detector and extractor grammar digests;
- binding proof and graph algorithm versions;
- schema, projection and canonicalization profile versions;
- validator/canonicalizer package hashes and configuration;
- resource limit configuration;
- source decoding and path normalization policy;
- declared deterministic environment profile.

If any member changes, the report is a different reproducibility envelope. Do not compare digests across different envelopes and call them equivalent.

## 3. Toolchain pinning

### 3.1 Python runtime

- Pin exact implementation and patch version, not only major/minor.
- Pin build distribution/container image digest and architecture where parser behavior could differ.
- Record compiler/build metadata when available.
- Do not rely on ast.parse feature_version to emulate an older interpreter; Python documents it as a best-effort grammar switch, not an exact compatibility guarantee.
- Run the parser with the exact target runtime used to define the extractor grammar.
- Any Python patch/minor upgrade requires parser conformance, source inventory comparison and a new parser-contract digest.

Python's AST API documents that feature_version is best-effort and that parsing behavior/AST details evolve. It also notes parsing alone does not perform all compiler scope checks. See https://docs.python.org/3/library/ast.html.

### 3.2 Dependencies

- Pin exact package versions and artifact hashes.
- Pin transitive dependencies and wheel/source distribution hashes.
- Record package name, version, distribution hash, import name and role.
- No floating versions, wildcard constraints or unpinned VCS dependencies.
- Do not install dependencies from the audited repository.
- Build the trusted parser environment separately from source checkout.
- Keep parser, schema validator and canonicalizer dependencies minimal.
- Any dependency update requires a clean full-run comparison and security review.

### 3.3 Runtime configuration

Explicitly set or record:
- locale and encoding;
- timezone as UTC for diagnostic timestamps;
- working directory policy;
- umask and file permission policy;
- environment allowlist;
- Python optimization level;
- Python hash seed policy;
- filesystem enumeration policy;
- newline/line-ending handling;
- canonical serializer settings;
- process parallelism and scheduling policy.

The canonical inventory must not depend on locale, timezone, current time, username, hostname, home directory, workspace path, filesystem enumeration order or process scheduling.

## 4. Determinism rules in parser and graph

### 4.1 Ordering

- Sort manifest paths by the declared bytewise path order.
- Traverse AST fields in the pinned deterministic order.
- Sort candidate ledger by source locator, extractor ID and detector ID.
- Sort set-like records/edges by stable semantic IDs.
- Preserve source order only for records where order is semantically meaningful.
- Never rely on directory listing order, set iteration order or hash-table iteration for canonical arrays.
- Sort graph adjacency lists before topological processing.
- Make tie-breaking in Kahn topological sort deterministic.
- Sort SCC diagnostics by stable node/edge IDs.
- Stable-sort findings by severity policy, finding code and source locator.

Python dictionaries preserve insertion order in supported language versions, but PR0 must not rely on incidental insertion order where data is logically a set. Hash randomization and unordered set iteration must not affect canonical output.

### 4.2 AST and source coordinates

- Pin exact Python AST version and parser flags.
- Preserve raw source bytes and their digest.
- Decode using one explicit encoding policy; do not guess per machine.
- Record AST column-offset semantics and test multibyte Unicode source.
- Normalize report paths to repository-relative POSIX separators.
- Never normalize source strings or identifiers silently.
- Avoid ast.unparse as a canonical source representation; source bytes are the evidence.
- Do not use compile/exec as a validation shortcut.

### 4.3 Parallelism

Initial PR0 should use one deterministic worker or deterministic partitioning with deterministic merge:
- each worker receives an immutable source subset and fixed config;
- worker outputs carry source partition identity;
- final merge sorts by stable IDs;
- duplicate record IDs are rejected;
- task completion order cannot influence report order;
- resource measurements may vary but remain outside canonical projection.

A single-threaded reference mode should exist for equivalence testing. Parallel mode cannot be accepted until its canonical projection equals the reference mode.

## 5. Environment normalization

### 5.1 Environment allowlist

Worker environment should be constructed from a minimal allowlist. All other variables are absent. The canonical report records the allowlist profile digest, not raw environment values.

Forbidden inputs include:
- wall-clock time;
- random seeds not explicitly fixed;
- host/user/workspace identity;
- network responses;
- environment variables inherited from developer/CI shells;
- current filesystem metadata such as mtime/ctime;
- mutable branch names or tags after snapshot resolution.

### 5.2 Time handling

- Canonical inventory excludes generated-at timestamps.
- Execution receipt records actual start/end timestamps separately.
- If any reproducible timestamp is required for an artifact, derive it only from immutable source metadata under an explicit policy such as SOURCE_DATE_EPOCH.
- Do not use SOURCE_DATE_EPOCH to falsify actual execution time in the receipt.
- Do not infer source age from build time or artifact mtime.

SOURCE_DATE_EPOCH is a source-derived reproducible timestamp convention; the specification requires it to be deterministic and intended for outputs that would otherwise embed current time. See https://reproducible-builds.org/specs/source-date-epoch/.

## 6. Reproducibility levels

| Level | Experiment | Required equivalence |
|---|---|---|
| R0 | Same process, same inputs, repeated projection | byte-identical canonical bytes |
| R1 | Fresh process, same host/runtime/config | byte-identical canonical bytes |
| R2 | Clean independent runner, same OS image/runtime | byte-identical canonical bytes |
| R3 | Different host, same OS/runtime/architecture | byte-identical canonical bytes |
| R4 | Different supported OS, same Python/parser contract | semantic projection equality; byte equality required unless platform variance is explicitly isolated |
| R5 | Different Python patch/minor or parser contract | no direct equivalence claim; requires migration/rebaseline |

R0–R3 are required for the initial reproducibility claim. R4 is a portability goal, not assumed. R5 is a new contract and requires a fresh baseline.

A semantic projection comparison must compare record identities, source locators, relationships, invariant inputs/outcomes and findings after only the explicitly permitted platform normalization. It must not ignore a real semantic difference.

## 7. Independent-run protocol

For each pinned baseline:
1. Run parser from a clean environment.
2. Save canonical bytes, report digest, schema digest and execution receipt.
3. Destroy parser process and temporary workspace.
4. Recreate environment from pinned toolchain lock/image.
5. Reacquire exact Git commit/tree/blobs.
6. Run full scan again with no cache.
7. Compare source manifest, canonical bytes and digest.
8. Compare diagnostic metadata separately; expected to differ in timestamps/timings.
9. Repeat on an independent runner.
10. Review any mismatch at the first differing canonical JSON pointer and source/proof graph node.

Acceptance:
- R0–R3 canonical bytes identical;
- all manifest/blob digests identical;
- all record and relationship IDs identical;
- no unexplained difference in findings/invariants;
- diagnostics differ only in allowed volatile fields;
- execution receipts correctly identify each independent run.

A digest equality without independently reacquiring source and rebuilding the report is not an independent-run test.

## 8. Cross-platform comparison

The parser should avoid OS-dependent behavior by reading verified blobs and using repository-relative paths. Still, platform differences can appear in:
- path handling and case sensitivity;
- Unicode filename behavior;
- filesystem permissions and symlinks;
- process/resource limit semantics;
- newline conversion if working-tree files are used;
- Python distribution/build details.

Cross-platform protocol:
- compare exact Git blob bytes, not checked-out file bytes;
- use normalized repository paths for report identity;
- keep platform-specific enforcement metadata outside canonical projection;
- compare semantic record/proof graph after approved normalization;
- require byte equality if the parser contract claims platform independence;
- otherwise document the exact fields that differ and why, and do not call the outputs byte-reproducible.

## 9. Nondeterminism detection

Finding codes:
- REP001 — canonical output differs across same-envelope runs.
- REP002 — environment contains undeclared input.
- REP003 — output depends on hash/set/directory iteration order.
- REP004 — timestamp/hostname/user/workspace leaks into canonical projection.
- REP005 — parser runtime/dependency is not pinned.
- REP006 — AST/parser contract differs from report declaration.
- REP007 — parallel and single-threaded projections differ.
- REP008 — cross-platform semantic projection differs without approved explanation.
- REP009 — source snapshot changed between acquisition and parsing.
- REP010 — cached result reused without matching full cache key.
- REP011 — clean full run differs from incremental run.
- REP012 — nondeterministic tie-break/order in graph or findings.

## 10. Cache policy

No persistent cache in initial PR0.

A future cache must key every stage by:
- raw source blob SHA-256 and Git object identity;
- exact Python runtime/build;
- parser build digest;
- AST/scope/binding version;
- detector/extractor/proof graph config digests;
- schema/projection/canonicalization version;
- relevant environment profile digest.

A cache entry must be content-addressed, integrity-checked and invalidated transitively. Cache miss must always be safe and must not change output. A cache hit must produce exactly the same canonical projection as a clean full run.

## 11. Provenance and claims

Execution receipt may describe:
- source snapshot;
- parser/verifier build;
- builder/runner identity;
- declared dependencies;
- invocation parameters;
- output artifact digests.

SLSA provenance emphasizes identifying the artifact subject, build process, builder and resolved dependencies. PR0 can adopt these fields conceptually but must not claim a SLSA level unless its authenticity/completeness requirements are independently met. See:
- https://slsa.dev/spec/v1.2/provenance
- https://slsa.dev/spec/v1.2/build-requirements

Unsigned local receipts are descriptive metadata, not authenticated attestations. A content digest proves byte identity relative to a recomputed digest; it does not prove who produced the report or whether the runner was trustworthy.

## 12. Acceptance tests to implement only after approval

- [ ] Exact Python runtime/build and parser dependencies are pinned.
- [ ] Environment allowlist is enforced.
- [ ] Locale/timezone/current time do not affect canonical projection.
- [ ] Filesystem enumeration order does not affect report.
- [ ] Python hash seed changes do not affect canonical output.
- [ ] Fresh-process R1 runs are byte-identical.
- [ ] Independent-runner R2/R3 runs are byte-identical.
- [ ] Parallel output equals single-threaded reference output.
- [ ] Cross-platform semantic comparison is documented and tested.
- [ ] Source bytes are acquired by immutable Git object identity.
- [ ] Cache is disabled in initial implementation.
- [ ] Any future cache hit equals clean full-run output.
- [ ] Execution receipt differs only in declared run-specific metadata.
- [ ] Schema/canonicalizer upgrades trigger the correct rebaseline process.

These are future acceptance requirements; no lockfile, runtime, parser, test, CI or cache was changed or executed in this batch.

## 13. Open decisions

- Exact supported Python implementation and patch version after the runtime compatibility review.
- Whether Python hash seed is fixed or randomized with all order-sensitive structures explicitly sorted; recommendation is to test both and require identical output.
- Exact OS/container image pinning mechanism.
- Whether R4 cross-platform byte equality is required or semantic equality is the formal target.
- Which independent runner types are available without paid infrastructure.
- Whether reproducible source timestamps are needed at all in PR0; current recommendation is none in canonical report.

## 14. **Next batch**

Batch 361 — Continue the PR0 source inventory and evidence-closure sequence.


**Batch 286 — PR0 Source Inventory Manifest Freeze, Path Set Reconciliation and Baseline Evidence Audit.**

- Reconcile the claimed fixed application manifest and dynamic test-source set against the pinned Git tree.
- Define exact source-role/path-set evidence, including missing, extra, renamed and mode-changed entries.
- Verify the baseline record counts against source evidence rather than copied report values.
- Freeze the authoritative PR0 scope before any implementation begins.
- Documentation-only; no parser, tests, workflow, dependency or source changes.
