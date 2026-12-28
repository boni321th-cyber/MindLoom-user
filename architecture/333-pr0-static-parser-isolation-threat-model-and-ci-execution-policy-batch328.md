# PR0 Static Parser Isolation Boundary, Threat Model and CI Execution Policy — Batch 328

**Document ID:** MINDLOOM-ARCH-333  
**Research batch:** 328  
**Status:** IN_RESEARCH / DRAFT — process isolation and CI trust specification; no workflow changes  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned main baseline:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 268, 320, 327, 330 and 332

---

## 1. Executive result

PR0 parses repository source as untrusted data. It must not import, instantiate or execute MindLoom application modules, and it must not inherit the privileges of the learner API, provider credentials or production deployment.

The parser requires two independent protections:
1. **Language-level non-execution:** only bounded AST parsing and explicitly permitted syntax extraction.
2. **Operating-system isolation:** read-only source mount, separate output mount, resource limits and restricted network/credentials.

A Python script that promises not to call eval is not itself a sandbox. Python's own AST documentation warns that parsing/evaluating hostile structures can still exhaust memory, C stack or CPU. A separate process boundary is mandatory.

The current CI workflows were inspected:
- .github/workflows/mindloom-tests.yml SHA 3e0199e343747893346564d20b847d38127bf20b;
- .github/workflows/engine-dependency-audit.yml SHA 66bc04ce510439552b019767b6e59fade8de734b.

They have read-only repository permissions at workflow scope, but they are not PR0 parser sandboxes. The main test workflow imports the FastAPI application, installs optional scientific packages, installs Chromium and has a manually dispatched Groq benchmark job with a secret. The dependency workflow runs the runtime-backed dependency audit script and restores pip caches. PR0 must be a separate, narrower job if CI is ever separately approved.

No workflow, source, parser, test, dependency, secret, token permission, OIDC setting or deployment was changed.

## 2. Protected assets and attacker model

### 2.1 Assets

- private repository source bytes;
- GitHub read-only token;
- CI artifact/report contents;
- cache entries consumed by later workflows;
- provider secrets such as GROQ_API_KEY;
- service-role/database credentials;
- runner environment and filesystem;
- source-manifest and evidence-ledger integrity;
- workflow permissions and approval boundaries.

### 2.2 Untrusted inputs

Treat all of these as untrusted:
- source files in a pull request;
- comments/docstrings/strings inside Python source;
- malformed/deeply nested ASTs;
- filenames and symlink targets;
- LFS pointers and submodule metadata;
- cache entries from untrusted triggers;
- resume artifacts;
- workflow inputs;
- CI artifact contents;
- GitHub API response data until hash-verified;
- source-controlled configuration used by the parser.

### 2.3 Threat catalogue

| ID | Threat | Impact | Required control |
|---|---|---|---|
| ISO001 | Parser imports application modules | executes import-time code and side effects | static AST only; import guard; isolated process |
| ISO002 | Parser invokes handler/loader/lambda | arbitrary application execution | no call/eval/exec/compile; no object construction |
| ISO003 | Malformed AST exhausts memory/stack/CPU | runner denial of service | pre-parse byte caps; process limits; timeout |
| ISO004 | Parser reads secrets from environment | credential exfiltration | no secret injection; environment allowlist |
| ISO005 | Parser uses network | source/secret exfiltration | network-denied process boundary |
| ISO006 | Parser writes into checkout | source tampering | read-only source mount |
| ISO007 | Parser follows symlink outside checkout | filesystem escape | no-follow path handling; mount boundary |
| ISO008 | PR changes parser and workflow to exfiltrate source | private source leakage | no secrets, read-only token, protected trusted workflow |
| ISO009 | PR poisons shared cache | later trusted workflow executes malicious cache content | no PR cache writes; no shared cache for PR0 initially |
| ISO010 | pull_request_target checks out and runs untrusted PR code | base-repo secrets/token compromise | do not use pull_request_target for parser execution |
| ISO011 | workflow_dispatch runs arbitrary branch with Groq secret | provider key exfiltration | trusted ref allowlist and protected environment for benchmark |
| ISO012 | resume artifact contains malicious/oversized JSON | parser/benchmark crash or memory exhaustion | size cap, schema validation, data-only parser |
| ISO013 | action tag is retargeted | supply-chain compromise | full commit-SHA pinning for third-party actions |
| ISO014 | artifact contains secrets/private data | report disclosure | redaction scan and allowlisted output |
| ISO015 | OIDC permission added casually | token minting and external trust expansion | no id-token permission for PR0 |
| ISO016 | cache restored from untrusted branch | poisoned parser inputs/dependencies | no cache or isolated trust namespace |
| ISO017 | artifact downloaded by wrong run ID | evidence substitution | bind run ID, commit, artifact ID and SHA |
| ISO018 | workflow runs on untrusted code with broad write token | repository modification | least-privilege permissions and no write scopes |
| ISO019 | test logs reveal environment/secrets | credential exposure | no secret env; bounded/redacted logs |
| ISO020 | sandbox escape or runner compromise | full runner compromise | minimal container/process privileges and disposable runner |

## 3. Static parser language boundary

Allowed:
- read bytes from an explicitly enumerated source root;
- compute SHA-256;
- parse Python with ast.parse;
- traverse AST nodes in a deterministic order;
- inspect node type, fields, source spans and literal values under explicit bounds;
- construct parser-owned dataclasses/dictionaries;
- write a report to a separate output directory;
- validate parser-owned report structures.

Forbidden:
- import or reload any MindLoom application module;
- import api.index, src.engines.*, capability_catalog, GlobalCore, router, validator or dependency audit modules;
- instantiate engines, registries, CapabilitySpec or handler objects;
- invoke functions, methods, lambdas or decorators found in source;
- eval, exec, compile, runpy, dynamic import or subprocess execution of application code;
- ast.literal_eval on arbitrary parsed expressions;
- ast.unparse as a source reconstruction mechanism;
- read arbitrary environment variables or home-directory files;
- network access, database access, provider access or secret access;
- write to source files or repository configuration.

Literal extraction must use explicit AST-node visitors with size/depth/item limits. It must not delegate arbitrary expressions to Python evaluation helpers.

## 4. Process isolation boundary

### 4.1 Process separation

The parser runs in a fresh process with:
- standard-library-only runtime;
- isolated Python mode;
- no user site packages;
- fixed locale/encoding;
- explicit environment allowlist;
- bounded CPU/wall time and memory;
- bounded process count and file descriptors;
- no application import path;
- no inherited secret variables.

A separate process is required because AST parsing itself can fail catastrophically on pathological structures.

### 4.2 Filesystem boundary

- Source checkout is mounted/read-only.
- Parser code is mounted/read-only.
- Output directory is separate and writable.
- Temporary directory is private, bounded and deleted after the run unless an evidence artifact is explicitly retained.
- No home directory, SSH directory, cloud credentials, browser profile, service-account JSON or host secrets are mounted.
- Symlinks are recorded as source objects and not followed beyond the source root.
- Output filenames are generated from validated IDs, not raw source-controlled paths.

### 4.3 Network boundary

The parser process should have no network route:
- no DNS;
- no HTTP(S);
- no loopback service access;
- no database sockets;
- no cloud metadata endpoint;
- no provider endpoint.

A Python-level monkeypatch or "we don't call requests" assertion is not a network boundary. The operating-system/container policy must enforce egress restrictions.

If the CI platform cannot enforce a no-network sandbox for the parser process, record network isolation as NOT_VERIFIED and do not claim the stronger sandbox property.

### 4.4 Container profile (design only)

A future disposable container may use:
- pinned image digest;
- non-root user;
- read-only root filesystem;
- read-only source mount;
- separate bounded output mount;
- no network;
- no Linux capabilities;
- no-new-privileges;
- memory/CPU/PID limits;
- no host Docker socket;
- no secret mounts.

The image acquisition step occurs before the isolated parser run. The parser itself must not download packages or images.

No container or sandbox was run in this batch.

## 5. Import and execution proof

The implementation must include static and dynamic controls.

### Static checks
- parser package imports only approved standard-library modules;
- no forbidden names or import statements in parser package;
- no call node in extractor code invokes a source-derived callable;
- no application module path is added to sys.path;
- no plugin, provider, database or SDK dependency exists.

### Runtime guard checks
- instrument Python import events and fail if any src.engines, api, capability_catalog or other application package is imported;
- instrument file access and fail on reads outside source root, parser runtime and approved output/temp paths;
- deny socket creation/connect;
- deny subprocess/process creation beyond the parser supervisor;
- deny writes under the checkout;
- capture forbidden attempt counters in the receipt.

Runtime guards are defense-in-depth; OS restrictions remain primary.

### Negative fixtures
- source contains import-time file write;
- source contains network call;
- source defines a malicious decorator;
- source loader lambda calls a function;
- source uses dynamic import;
- source uses an infinite loop inside a function body;
- source has deeply nested expressions;
- source includes a symlink to an outside file;
- source contains huge string/collection literals.

Expected: parser records source syntax or unresolved findings without executing any payload. Pathological input terminates within configured limits.

## 6. Current CI workflow findings

### 6.1 mindloom-tests.yml

Verified source:
- workflow permissions: contents: read, actions: read;
- triggers: pull_request to main, push to main/work/**/vercel-native-migration, workflow_dispatch;
- unit job imports api.index to inspect routes and installs base plus optional science-core dependencies;
- migration job creates a disposable PostgreSQL 17 service and synthesizes auth.users and voice_generation_jobs before applying the owner migration;
- topic-benchmark is workflow_dispatch-only and uses secrets.GROQ_API_KEY;
- benchmark accepts resume_run_id, downloads a previous artifact using github.token, then parses the JSON checkpoint;
- web-build installs npm dependencies, Playwright Chromium and builds Next.js.

Assessment:
- global repository token scopes are read-only, which is appropriate for normal test jobs;
- the workflow is not a pure parser environment because it imports application modules and installs optional/runtime packages;
- the manually dispatched benchmark runs code from the selected ref and injects a provider secret; the selected ref must be restricted to trusted code before dispatch;
- resume artifacts must be treated as untrusted data and validated with strict byte/schema bounds;
- the migration job tests one additive migration against a synthetic baseline, not a full migration chain.

### 6.2 engine-dependency-audit.yml

Verified source:
- workflow permission: contents: read;
- triggers: path-filtered push/pull_request and workflow_dispatch;
- uses pip caching;
- runs scripts/audit_engine_dependencies.py, which is runtime-backed and imports application modules;
- runs optional dependency import smoke tests;
- uploads an inventory artifact with 30-day retention.

Assessment:
- not suitable as the PR0 static parser entrypoint;
- cache trust boundaries must follow GitHub's cache security model;
- the audit's runtime imports and optional package installs are outside PR0's static-only scope;
- no new permissions are required for a local-only PR0 report.

## 7. Future PR0 CI policy — if separately approved

### 7.1 First release recommendation

First implementation should be local-only and omit CI workflow changes, consistent with Document 320/327.

If a separate CI job is later approved:
- run only on trusted push to main or explicit workflow_dispatch from main;
- do not run with provider/database/service secrets;
- set least-privilege token permissions, preferably only contents: read;
- explicitly disable all other permissions;
- set checkout credentials persistence off;
- pin actions to full commit SHAs;
- use no dependency cache in the initial parser job;
- do not request OIDC/id-token permissions;
- do not upload raw source blobs or environment dumps;
- upload only the redacted report, findings and acquisition receipt;
- record run ID, commit SHA, workflow file SHA, artifact ID, artifact digest and retention period;
- do not use pull_request_target to execute PR-controlled parser code;
- do not consume untrusted PR artifacts in privileged follow-up workflows.

### 7.2 Pull-request trust options

Option A — no PR parser run:
- PR changes are reviewed and tested locally;
- parser CI runs after merge on trusted main;
- simplest and safest initial approach.

Option B — isolated untrusted PR run:
- no secrets;
- read-only token;
- no shared cache writes;
- parser code itself is from a trusted base commit, while PR source bytes are treated as data;
- no privileged workflow consumes its artifact without verification;
- process is network-restricted and resource-bounded.

Option B requires a carefully designed workflow trigger and checkout boundary. A pull_request_target workflow must never check out and execute untrusted PR code. If those properties cannot be proven, use Option A.

### 7.3 Cache policy

- Initial PR0 job: no cache.
- If caching is later approved, cache only immutable parser/runtime dependencies, never source-derived executable content.
- Fork/untrusted PR runs cannot write caches used by trusted main workflows.
- A cache restored by a privileged workflow is re-hashed and schema-validated before use.
- No secret, token or environment value is stored in cache.
- Cache poisoning attempts are included in CI threat tests.

### 7.4 Artifact policy

- Artifact contents are data-only.
- No raw source dump, .env, test database dump or full provider output.
- Artifact name includes snapshot ID and report schema version.
- Artifact SHA-256 is recorded in the run receipt.
- Retention is explicit and minimal.
- Artifact upload is not an authenticity signature.
- Do not add GitHub artifact attestations or OIDC for frequent parser test runs; any future provenance attestation is a separate approval.

## 8. Workflow action supply-chain controls

Current workflows use action version tags such as actions/checkout@v4, actions/setup-python@v5, actions/setup-node@v4 and actions/upload-artifact@v4.

For a future hardened PR0 workflow:
- pin every third-party action to a reviewed full commit SHA;
- retain a human-readable version comment;
- review action source and permissions;
- minimize action count;
- avoid third-party actions where a short shell/standard-library step is sufficient;
- record action SHA and workflow SHA in the CI receipt;
- do not automatically update action pins without review.

No current workflow pins were changed.

## 9. CI trigger/permission matrix

| Trigger | Parser execution | Secrets | Token permissions | Cache writes | Evidence status |
|---|---|---|---|---|---|
| Local operator run | allowed after implementation approval | none | none | local isolated cache only | local receipt |
| Trusted push to main | allowed if CI approved | none | contents:read only | no initial cache | trusted CI receipt |
| Fork pull_request | not in first release | none | read-only if used | no writes | untrusted advisory only |
| Same-repo pull_request | not in first release | none | read-only | no writes | untrusted advisory only |
| workflow_dispatch on main | allowed if explicitly approved | none | contents:read only | no initial cache | trusted run receipt |
| workflow_dispatch on arbitrary branch | prohibited | none | none | none | reject |
| pull_request_target | prohibited for parser execution | none | none | none | reject |
| workflow_run consuming PR artifact | prohibited unless isolated verification flow exists | none | read-only | none | untrusted until verified |

## 10. Acceptance gates

- [ ] Parser package imports only approved standard-library modules.
- [ ] No application module import is observed in a fresh process.
- [ ] No source-defined function, loader, lambda or decorator is invoked.
- [ ] Source mount is read-only.
- [ ] Output mount is separate and bounded.
- [ ] Network access is denied at OS/container level.
- [ ] No secrets or provider/database keys are present in environment.
- [ ] Process memory, CPU, wall time and PID limits are enforced.
- [ ] Malformed/deep AST fixtures terminate safely.
- [ ] Parser cannot write to source checkout or home directory.
- [ ] Cache poisoning and cross-repository cache reuse are rejected.
- [ ] CI token permissions are least-privilege and no OIDC is requested.
- [ ] Workflow trigger cannot execute untrusted code with secrets.
- [ ] Artifact contains only redacted report/evidence metadata.
- [ ] Every CI artifact is bound to exact commit/workflow/run IDs and digest.
- [ ] Workflow actions are SHA-pinned in the hardened job.
- [ ] No pull_request_target execution of untrusted parser code.
- [ ] No new workflow is added before separate owner approval.

## 11. Findings

- ISO001 — static AST parsing is not a complete security boundary; process isolation is required.
- ISO002 — Python AST parsing can exhaust memory, C stack or CPU on pathological input.
- CI001 — existing main test workflow imports application code and installs optional science dependencies; it is not a PR0 parser environment.
- CI002 — existing dependency audit is runtime-backed and cache-using; it is not a pure static parser.
- CI003 — manual Groq benchmark workflow dispatch injects a provider secret into selected-ref code; trusted-ref restrictions are required before future use.
- CI004 — resume artifact is untrusted input and must be size/schema validated.
- CI005 — current workflow action tags are not full SHA pins.
- CI006 — future PR0 CI should initially run only on trusted main/manual main, with no secrets, cache, OIDC or write permissions.
- CI007 — PR0 local-only first release remains the safest scope; CI workflow changes require separate approval.
- No workflow, source, test, dependency, secret, permission, OIDC, database, merge or deployment changes.

## 12. External technical references

- GitHub Actions secure use: https://docs.github.com/en/actions/reference/security/secure-use
- GitHub Actions workflow permissions: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- GitHub Actions cache security: https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching
- GitHub pull_request_target security: https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target
- GitHub workflow artifacts: https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts
- GitHub artifact attestations: https://docs.github.com/en/actions/concepts/security/artifact-attestations
- Python AST documentation: https://docs.python.org/3.14/library/ast.html

## 13. Next batch

**Batch 329 — PR0 Parser Test Strategy, Adversarial Corpus Design and CI Acceptance Evidence.**

- Consolidate positive, negative, mutation, isolation, resource and deterministic replay tests into a non-dummy test strategy.
- Map EX01–EX18 and CD001–CD048 to required gold source examples and expected outputs.
- Define how each test fixture is derived from real pinned source or a minimal synthetic adversarial mutation.
- Specify test execution separation between local parser tests, untrusted PR checks and trusted-main evidence.
- Documentation-only; no parser, tests, workflow, dependency, source, database, merge or deployment changes.
