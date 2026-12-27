# PR0 Architecture Research Closure, Unresolved Decisions and Owner Approval Readiness — Batch 299

**Document ID:** MINDLOOM-ARCH-304  
**Research batch:** 299  
**Status:** IN_RESEARCH / DRAFT — research closure package; owner decisions pending; implementation not authorized  
**Application source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 (last explicitly verified baseline recorded in the master plan at Batch 263)  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Batches 263–298 and approval records 233/261

---

## 1. Executive decision

PR0 architecture research has reached a coherent proposal for a static-only, source-bound capability inventory and CI evidence pipeline. The proposal is not yet implementation-ready for owner approval because several material decisions and repository facts remain unresolved.

**Recommendation: close this research tranche as a DRAFT architecture proposal, not as an approved implementation specification.**

Do not create the parser, tests, schemas, fixtures, CI workflow, artifact storage, attestation permissions or release automation until:
1. the owner resolves D-01–D-14 in the canonical decision record;
2. the exact source scope and CI workflow location are reverified against the intended current main commit;
3. the final parser/report contract is approved;
4. a separate implementation authorization explicitly names the permitted files and operations.

This closure is not a claim that the parser exists, that the inventory is complete, that capability correctness has been proven, or that MindLoom production architecture has been frozen.

## 2. Research scope reconciled

The PR0 research tranche spans:
- repository/source baseline and file-manifest verification;
- 25 Subject Engine source declarations and inheritance/shared-registration structure;
- 58 capability declarations and 111 raw registration rows;
- router, validator, API request/persistence and test-reference parity;
- independent-oracle/authoritative-evidence classifications;
- static-only parser safety and no-import/no-execution boundary;
- EX01–EX18 exact extraction grammar;
- CD001–CD048 broad candidate discovery;
- R0–R5 resolution confidence and terminal candidate classification;
- BND001–BND020 adversarial binding findings and 80 mutation cases;
- bounded binding/interprocedural proofs;
- source-to-report proof graph, invalidation and cache policy;
- failure recovery, partial report semantics and atomic publication;
- canonical report identity/serialization, artifact integrity, safe extraction and provenance/attestation trust policy.

The research documents define a proposed static inventory boundary. They do not establish runtime correctness of the 25 engines or correctness of all 58 capability outputs.

## 3. Consolidated readiness matrix

| Area | Research result | Evidence status | Gate before implementation |
|---|---|---|---|
| Source baseline | Main commit and 41 critical files recorded in master plan at Batch 263 | Historical evidence; current HEAD must be rechecked | Pin exact intended commit/tree |
| Subject engines | 25 subject engines included in source inventory | Static source map only | Re-fetch all files at pinned commit |
| Capabilities | 58 declarations; 111 raw registration rows | Source-derived inventory, not correctness proof | Reconcile every row to approved semantic identity |
| Routing | Router, allowed-subject and validator sets inventoried | Static parity evidence | Recheck source and exact API/runtime path |
| API | Request subject pattern and persistence mapping reviewed | Static mapping only | Verify API workflow and all paths against pinned source |
| Tests | 55 direct matrix rows plus shared/regression/optional references catalogued | References do not prove output correctness | Confirm test source set and test execution evidence |
| Independent correctness | A1/A2 evidence not complete for all capabilities | NOT PROVEN | Define capability-specific oracle/reviewer evidence |
| Resource safety | Resource classes and controls proposed | Budgets unmeasured | Measure parser and handler resource bounds separately |
| Parser safety | Static-only no-import/no-execution model specified | Design proposal only | Threat-model review and adversarial tests |
| Extractor grammar | EX01–EX18 patterns specified | Source-pattern design; no parser implementation | Freeze grammar against pinned source |
| Candidate discovery | CD001–CD048 detector model specified | Design proposal | Independently review gold candidate inventory |
| Binding proofs | Six bounded proof patterns and 80 adversarial mutations specified | Design proposal | Approve proof scope and implement only exact patterns |
| Proof graph | Content-addressed DAG and invalidation rules specified | Design proposal | Validate graph completeness and deterministic identities |
| Recovery/publication | COMPLETE/PARTIAL/FAILED, immutable artifacts and pointer rules specified | Design proposal | Select actual storage backend and test atomicity |
| Canonical report | Field/identity/serialization/digest design exists through Batch 295 | Proposal; owner decisions unresolved | Approve schema and canonical ID policy |
| Artifact integrity | Hash chain, post-upload read-back and safe extraction specified | Proposal | Verify actual CI artifact service behavior |
| Attestation | No attestation in untrusted PR job; optional protected-main baseline only | Policy recommendation | Owner/security approval; no permissions enabled |
| CI integration | Existing audit script is unsuitable; exact workflow YAML path not identified | Repository fact unresolved | Locate workflow from pinned tree; do not guess |
| Production integration | PR0 is a static audit, not a runtime engine integration | Out of scope | Separate architecture and implementation work |

## 4. Non-negotiable safety properties

The following must survive any future simplification:
- no importing or executing application modules, engine classes, capability loaders, learner code or test modules;
- no network, database, provider, secret or environment-dependent runtime behavior in the parser job;
- source bytes must be pinned by commit/tree/blob and independently hashed;
- every candidate must have a terminal classification; unsupported syntax must remain visible;
- no arbitrary Python expression evaluation, dynamic import resolution or unbounded interprocedural inference;
- source changes invalidate all dependent proof descendants;
- PARTIAL and FAILED reports must never masquerade as COMPLETE;
- no stale complete artifact may be relabeled as current for a newer source commit;
- PR-originated code must not receive OIDC/attestation permissions;
- attestation, if later approved, is provenance evidence only, not correctness evidence;
- no capability may be labeled correct merely because a handler executes or a test returns success.

## 5. Owner decisions D-01–D-14

The canonical decision register remains:
[238 — Owner Architecture Approval Record and Decision Revision Protocol](238-owner-architecture-approval-record-and-decision-revision-protocol-batch233.md).

The current master/README state records D-01–D-14 as PENDING. This batch does not invent or silently resolve those decisions. Before implementation, the owner must review the exact wording and record an explicit choice, rationale and any constraints in the canonical register.

Decision domains that must be closed include:
- scope and acceptance boundary of PR0;
- approved subject/capability identity and naming policy;
- exact source manifest and handling of new files;
- parser runtime and grammar version;
- report schema, stable identity and canonicalization policy;
- treatment of unsupported/dynamic syntax;
- independent evidence and confidence thresholds;
- resource and output limits;
- artifact retention and publication location;
- CI trigger and trust boundary;
- attestation/provenance policy;
- permitted implementation files and test scope;
- release gate and rollback;
- conditions for architecture freeze and future expansion.

If the canonical D-01–D-14 record differs in numbering or wording, that record is authoritative; this summary is a checklist, not a replacement decision register.

## 6. Technical recommendations versus owner choices

### Technical recommendations
1. Keep PR0 static-only and standard-library-only where practical.
2. Run a complete source/test scan on every initial invocation; defer incremental cache reuse.
3. Preserve unresolved findings rather than guessing.
4. Require independently reviewed gold candidate inventory and zero silent omissions.
5. Keep correctness assurance separate from source inventory completeness.
6. Use immutable artifacts and conditional pointer updates.
7. Keep untrusted PR jobs without OIDC/attestation permissions.
8. Keep implementation and production deployment as separate approvals.

### Owner choices
- Whether to authorize PR0 at all;
- which CI trigger(s) are permitted;
- whether to retain artifacts and for how long;
- whether to attest a protected-main baseline;
- whether to approve any new parser/schema/test files;
- when architecture is considered frozen.

No technical recommendation above should be treated as owner approval.

## 7. Repository verification still required

The master plan records:
- application main HEAD verified at Batch 263 as 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- 25/25 engine files, 7/7 shared/global/router/validator/API files and 9/9 core test files matched the source map at that point;
- a GitHub Actions run for that commit passed 655 Python unit tests, 2 browser playback tests, Next.js production build and disposable PostgreSQL migration validation; topic benchmark was skipped;
- the exact CI workflow YAML path was not identified and must not be guessed;
- existing scripts/audit_engine_dependencies.py is runtime-backed and unsuitable for the static parser boundary.

These are historical, commit-bound observations. Before implementation, re-fetch the intended main branch commit, tree, all source files and workflow directory. Do not infer current state from a prior commit or documentation branch.

The documentation branch is separate from main. This research batch must not merge it.

## 8. Minimum implementation authorization packet

A future implementation request should be considered actionable only when it includes all of the following:

1. **Approved decision record:** D-01–D-14 resolved or explicitly deferred with owner rationale.
2. **Pinned source manifest:** exact commit/tree, paths, file modes, blob IDs and raw hashes.
3. **Approved scope:** parser package path, schema path, test path, workflow path and artifact destination.
4. **Frozen grammar:** EX01–EX18 plus detector/binding rules, including explicitly unsupported syntax.
5. **Gold inventory:** independent source-span-bound candidate and record review.
6. **Safety plan:** no-import/no-execution proof, sandbox/resource limits and adversarial threat cases.
7. **Validation plan:** deterministic golden reports, FP/FN checks, schema/JCS digest verification and CI isolation.
8. **Publication plan:** partial/complete separation, immutable artifact policy, retention and read-back verification.
9. **Rollback plan:** remove/disable the CI job without changing application runtime or deployment.
10. **Explicit authorization:** exact actions permitted; implementation authorization does not imply merge/deploy authorization.

If any item is absent, the work remains research/design only.

## 9. Explicit non-goals and non-claims

This research tranche does not:
- implement or activate any Subject Engine;
- change GlobalCore, router, planner, orchestrator, validator or lesson generation;
- prove the 58 capabilities correct;
- prove A1 independent-oracle or A2 authoritative evidence for all capabilities;
- establish production performance or learner-scale capacity;
- establish browser/audio/voice pedagogy quality;
- authorize dependency installation;
- authorize CI workflow modification;
- authorize database changes, merge, release or deployment;
- freeze the full MindLoom architecture.

## 10. Research closure status

<badge>RESEARCH TRANCHE: DRAFT CLOSED FOR REVIEW</badge>

- PR0 research design: consolidated through Batch 299.
- Owner decision register: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- CI workflow changes: NOT AUTHORIZED.
- Merge/deployment: NOT AUTHORIZED.

"Closed for review" means this tranche has a consolidated decision package. It does not prevent further research if the owner asks to reopen a specific question, and it does not claim all uncertainties are resolved.

## 11. Recommended next step

The next responsible action is owner review of the canonical D-01–D-14 decision register and the implementation authorization packet. If the owner does not approve implementation, keep this branch documentation-only and continue only with specifically requested research gaps.

**No automatic transition to implementation occurs at the end of Batch 299.**
