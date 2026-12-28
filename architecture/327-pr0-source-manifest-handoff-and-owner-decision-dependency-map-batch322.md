# PR0 Source Manifest Handoff Packet and Owner Decision Dependency Map — Batch 322

**Document ID:** MINDLOOM-ARCH-327  
**Research batch:** 322  
**Status:** OWNER HANDOFF PACKET — decision status unchanged; no approval inferred  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned main baseline:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned main tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Canonical approval record:** Document 238  
**Final decision pack:** Document 266  
**Parent:** Documents 238, 266, 320 and 326

---

## 1. Owner-facing summary

MindLoom's architecture research has a detailed report-only inventory design, source audits and database security evidence plan. It is not ready for implementation authorization.

The current state is:
- 41/41 historical critical files match the recorded SHA map.
- 20 supplementary source/toolchain/test/deployment files were fetched and SHA-bound.
- Additional frontend/API/audio/migration paths were fetched in Batch 317; the overlapping sets have not yet been merged into a unique full manifest.
- The full recursive Git tree is not available through the current GitHub connector action set.
- The frontend subject picker exposes only 14 of 25 canonical GlobalCore subjects.
- Eight Supabase tables and two RPC names are referenced, but complete SQL definitions, remote migration history, live schema, RLS, grants and RPC ACLs remain unverified.
- Assessment submission requires database-level atomicity; current API pre-read checks alone do not prove replay safety.
- D-01–D-14 remain PENDING.
- Architecture is NOT FROZEN.
- PR0 implementation, CI workflow changes, PR creation, merge, database changes and deployment are NOT AUTHORIZED.

The next safe activity is a source-tree and read-only database evidence acquisition after the necessary access method is available. No source-code change should be made to "fix" the findings during this research-only stage.

## 2. Current evidence packet

| Evidence | Verified result | Remaining limitation |
|---|---|---|
| Main commit/tree | Commit 58b2f5a... and tree 60c7a46... | Must refresh if main advances |
| Historical source set | 41/41 SHA matches | Not full repository |
| Supplementary set | 20 additional paths SHA-bound | Overlaps with historical and Batch 317 sets |
| Frontend | page/layout/styles/audio/Supabase client/package/config fetched | Full app tree and E2E filename inventory unavailable |
| Subject contract | 14/25 canonical engines selectable in UI | 11 canonical IDs missing from current picker |
| API routes | 7 frontend paths match FastAPI route definitions | Request/response and live end-to-end parity not proven |
| SQL migrations | One voice ownership migration directly identified | Full migrations/schema tree not enumerated |
| Database tables/RPCs | 8 table names and 2 RPC names referenced by source | SQL definitions, remote schema and grants unknown |
| RLS/security | Target policy matrix and threat model documented | Live policies and effective privileges not inspected |
| CI/deployment | Main workflows, Vercel/Render manifests fetched | External dashboard state unverified |
| Lockfile | Six conventional root lockfile names not found by direct path probes | Full-tree absence not confirmed |
| PR0 parser | Grammar, discovery, proof graph, FP/FN and safety rules specified | No parser implementation or generated report exists |

## 3. D-01–D-14 decision dependency map

Document 238 remains the single owner approval record. The following table maps each decision to PR0's strictly static report-only scope.

| ID | Canonical decision | Required for a raw static inventory? | PR0 treatment if explicitly deferred | Required before |
|---|---|---|---|---|
| D-01 | CapabilitySpec plus Pydantic v2 input/output models as canonical contract | No, if parser records raw source declarations only | Inventory observed fields and missing schema evidence; do not create models | PR1 typed contracts and PR4 execution |
| D-02 | knowledge_search canonical; domain_query compatibility alias | No, if raw IDs remain distinct | Record both raw names and source relationships; do not merge semantics | PR1/PR4 routing and retrieval behavior |
| D-03 | Final capability identity grammar | Not for source-span-bound raw records; yes for canonical normalized IDs | Use source path + raw declaration ID as evidence identity; mark canonical ID unresolved | PR1/PR4 contract, persistence and routing |
| D-04 | Versioned SubjectRegistry and exact alias normalization | Not for extracting literal subject strings | Preserve exact observed subject/alias values; no fuzzy normalization | PR1/PR3/PR4 cross-layer subject changes |
| D-05 | JSON Schema 2020-12 and OpenAPI 3.1.2 projection | No for Python AST parsing; yes for API/schema generation | Keep PR0 report schema separate and do not change HTTP schemas | PR1/PR2 API contract changes |
| D-06 | RFC 8785 JCS plus SHA-256 canonical digest | Not for raw source SHA-256; yes for a cross-language canonical report digest | Emit sorted diagnostic JSON and raw byte hash only; label it noncanonical, or keep canonical digest gate blocked | PR0 COMPLETE report digest and PR1 cross-language contract |
| D-07 | Raw JSON byte cap, duplicate-key and non-finite rejection | No | Record current API parser boundary as observed; do not modify ingress | PR2 request ingress |
| D-08 | Explicit subject preserves same-subject grounded capability | No | Inventory current behavior and flag mismatch; no route behavior change | PR4 routing behavior |
| D-09 | Per-capability routing dispositions | No to enumerate declarations; yes to certify route safety | Report raw current routes and unresolved policy; do not assign production readiness | PR1/PR4 activation |
| D-10 | Contract-generated structural/semantic validator policy | No to inventory current validator lists | Extract raw allowlists and parity findings; do not generate/change validator | PR4 validator/orchestrator |
| D-11 | Dependency readiness and measured resource admission | No for a parser that never imports/runs engines; parser itself still needs bounds | Keep parser resource limits separate from engine budgets; no runtime execution | PR2/PR5/PR9/PR10 |
| D-12 | Physics linear_kinematics then ICT base_conversion pilots | No | Inventory current source and tests without enabling pilots | PR5 pilot authorization |
| D-13 | Report-only → shadow schema → shadow routing → canary → parity → retire | Not for local documentation; yes before CI or live rollout | Keep PR0 local-only; no workflow or routing integration | CI workflow and PR4 rollout |
| D-14 | Separate architecture, implementation, merge and deployment approvals | Yes as a governance constraint | No deferral: every action retains its separate approval boundary | Every implementation, PR, merge and deployment action |

### 3.1 Important interpretation

"Not required for a raw static inventory" does not mean a decision is approved or irrelevant. It means the parser may report source facts without resolving the product-policy question.

If a decision is deferred:
- preserve the raw source value;
- attach an explicit unresolved decision reference;
- do not normalize, merge, generate, execute or activate behavior based on an assumed default;
- prevent the report from claiming a policy-complete or production-ready status.

D-03 and D-06 are especially sensitive. A raw source inventory can be useful before final identity and digest choices, but it must not claim canonical capability identity or canonical cross-language report integrity until the relevant decisions and evidence gates are satisfied.

## 4. Mandatory decisions versus explicitly deferrable decisions

### 4.1 Mandatory before any implementation

- **D-14:** approval stages remain separate and non-transitive.
- A separate PR0 implementation authorization tied to exact repository, base commit, branch, paths, tests, dependency policy and commands.
- Confirmation that the source manifest is sufficiently complete for the exact claimed output. If it remains partial, the first report must say PARTIAL and must not claim complete inventory.
- Parser isolation, no application imports/execution, and bounded file/node/depth/time/output limits.
- Owner review of the raw identity and digest treatment if D-03/D-06 remain pending.

### 4.2 Can be deferred for a strictly static, local-only PR0

D-01, D-02, D-04, D-05, D-07, D-08, D-09, D-10, D-11, D-12 and D-13 may be deferred only if:
- no runtime source is changed;
- no API/DB/frontend contract is generated or rewritten;
- no capability is activated or promoted;
- no CI workflow or production route is changed;
- the report records observed facts and unresolved policy state;
- the owner explicitly accepts this deferral in the PR0 authorization.

D-03 and D-06 require explicit treatment because report record identity and digest semantics are affected. They can be deferred only by using raw source-bound record IDs and noncanonical report hashes, with the corresponding completeness limitation visible.

## 5. Exact evidence still required from repository access

### 5.1 Git tree

The required input is the pinned tree SHA, not a branch name. The Git Trees API must return the complete tree or all subtrees after truncation handling.

Required result:
- every path;
- file mode and object type;
- blob/tree/submodule SHA;
- file size where applicable;
- no duplicate normalized path;
- no unvisited subtree;
- a deterministic unique path count.

The current GitHub connector does not expose a tree-list action. A supported Git Trees API client or a verified local checkout at the pinned commit is required. No guessed path list can replace this evidence.

### 5.2 Supabase database

The minimum database evidence method is:
- an approved read-only role;
- exact target project identity;
- no service-role key;
- no production row reads;
- read-only catalog queries from Document 325;
- redacted output receipts;
- a separate disposable local Supabase/Postgres environment for tests.

The owner/administrator must decide whether to provide a read-only connection, a schema-only export, or a reviewed catalog evidence bundle. No credentials should be pasted into the chat.

## 6. Required approval packet formats

### A. Read-only Git tree acquisition

Must specify:
- repository and pinned commit/tree;
- permitted read-only API operation;
- whether a local archive/checkout may be used;
- expected path/mode/blob manifest artifact;
- no write, branch update, PR, merge or deploy.

### B. Read-only database evidence acquisition

Must specify:
- target Supabase project reference in non-secret form;
- read-only access method/role;
- exact allowed catalog queries;
- explicit prohibition on learner-row reads and all writes;
- output location and redaction rules;
- approval for schema-only evidence, not migration or test execution against production.

### C. PR0 implementation

Must specify:
- exact main base commit SHA;
- new implementation branch;
- exact allowed file paths;
- parser/report/test files permitted;
- dependency allowlist or explicit no-new-dependency rule;
- permitted local commands and test scope;
- no CI workflow in first commit unless separately approved;
- no PR/merge/deployment unless separately approved.

## 7. Owner response record — not prefilled

No response is inferred from prior "allow" or "next" messages.

The owner may record:
- all 14 recommended defaults approved;
- a subset approved with exact alternatives;
- all decisions remain pending while research continues;
- permission for a specific read-only tree or database evidence acquisition;
- a separate PR0 implementation authorization with exact path allowlist.

Document 238 must be updated only after the owner explicitly chooses one of these actions. This document does not change its status table.

## 8. No-go conditions

Stop before implementation if:
- the pinned main SHA changes and source manifest is not refreshed;
- the tree is incomplete or truncated without subtree traversal;
- required files have mismatched hashes;
- any required parser output depends on runtime imports or arbitrary evaluation;
- a raw identity is silently normalized despite D-03 pending;
- a canonical digest is claimed without D-06/JCS approval and cross-language proof;
- a database function's owner/security mode/ACL cannot be inspected;
- service-role operations lack row-scope and function-level invariants;
- a cross-user or replay test fails;
- the allowed implementation path list is not explicit;
- a proposed change expands into frontend, API, handler, database, CI, dependency, merge or deployment work without separate authorization.

## 9. Current conclusion

- D-01–D-14: PENDING.
- Architecture: NOT FROZEN.
- Source manifest: PARTIAL.
- Database evidence: UNVERIFIED.
- Frontend/API contract: PARTIAL.
- PR0 implementation: NOT AUTHORIZED.
- CI workflow changes: NOT AUTHORIZED.
- PR creation/merge/deployment: NOT AUTHORIZED.
- Documentation-only research: continues.

## 10. Next batch

**Batch 323 — PR0 Evidence Ledger Normalization and Cross-Document Consistency Audit.**

- Reconcile all evidence IDs, findings, source SHAs, path sets and decision references across the 41/61-file baseline and Batches 317–322.
- Detect stale counts, duplicated path records, conflicting status labels and stale README/master-plan pointers.
- Define one normalized evidence ledger schema without creating a parser or changing application code.
- Produce a correction list for documentation inconsistencies only.
- Documentation-only; no source, tests, database, dependencies, CI, merge or deployment changes.
