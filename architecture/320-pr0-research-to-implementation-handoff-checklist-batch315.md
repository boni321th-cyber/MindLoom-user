# PR0 Research-to-Implementation Handoff Checklist: Source Refresh, Owner Decisions, Scope Freeze and Safe First Commit — Batch 315

**Document ID:** MINDLOOM-ARCH-320  
**Research batch:** 315  
**Status:** IN_RESEARCH / DRAFT — handoff checklist only; implementation not authorized  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 (must be refreshed before any implementation)  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 238, 266, 304–319

---

## 1. Executive result

The research tranche now has sufficient detail to define a safe implementation handoff, but not sufficient owner authorization to begin it.

The next implementation attempt must not start by editing GlobalCore, router, handlers, API models, validator or production workflows. The smallest safe first slice is a standalone, static-only source inventory tool that:
- reads a pinned source manifest from the checked-out repository;
- parses Python source with CPython 3.12 AST;
- imports and executes no application modules;
- records source hashes and source spans;
- discovers broad candidates before exact extraction;
- emits COMPLETE/PARTIAL/FAILED reports;
- performs no runtime routing, handler execution, API request or database operation.

Even this first slice requires an explicit implementation authorization tied to exact paths and a fresh source baseline. This batch does not grant that authorization.

## 2. Preconditions before implementation

### 2.1 Refresh the application source snapshot

At the start of any future implementation:
1. fetch current main branch HEAD and tree SHA;
2. confirm repository identity;
3. fetch the complete source manifest from that exact commit;
4. verify file paths, modes, Git blob IDs and raw SHA-256;
5. fetch all 25 subject engine files, shared/global/router/validator/API files and required tests;
6. fetch current requirements, Python version, Render config and all workflow YAML;
7. verify branch protection/rulesets and external deployment settings with authorized access;
8. compare the new snapshot against the Batch 263/305 baseline and record all drift.

If main HEAD differs from 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443, do not reuse the old source-span gold inventory or assume prior counts remain true.

### 2.2 Reconcile owner decisions

Before implementation, review Document 238 and record each D-01–D-14 as:
- APPROVED;
- REVISED;
- DEFERRED with rationale;
- REJECTED.

Do not treat a missing response as approval.

Known decision blockers:
- D-01: capability-specific Pydantic models do not exist in current source;
- D-02: domain_query/knowledge_search share one handler, but owner must choose canonical identity;
- D-03: canonical ID string grammar conflicts between Documents 226 and 238/266/305;
- D-04: 25 canonical subjects and 19 aliases differ across GlobalCore, router, API and persistence;
- D-05: FastAPI default OpenAPI 3.1.0 differs from the proposed 3.1.2;
- D-06: current catalog hash is not RFC 8785 JCS;
- D-07: raw JSON ingress limits/duplicate-key policy are not established;
- D-08: explicit subject API override discards valid same-subject grounded capabilities;
- D-09: BLOCKED chemical_equilibrium is still router-exposed; SIO capabilities are exposed via untyped LLM extraction;
- D-10: validator is post-execution and not a correctness oracle or route authorization system;
- D-11: resource budgets, timeouts, concurrency admission and worker isolation are unmeasured/unimplemented;
- D-12: pilot pair needs typed schemas and independent oracle evidence;
- D-13: rollout/branch protection/deployment trust must be approved;
- D-14: approval boundaries must remain separate.

Not every product decision necessarily needs to be finalized to build a read-only source parser. However, any decision deferred for PR0 must be explicitly marked as not required for PR0 and must not be silently assumed by the parser.

## 3. Minimal first implementation slice (proposal only)

### 3.1 Proposed isolated package boundary

Proposed location (not approved):
- scripts/pr0_inventory/ — parser and deterministic report builder;
- scripts/pr0_inventory/source_manifest.json — pinned path/hash manifest;
- scripts/pr0_inventory/report.schema.json — report structure schema;
- tests/pr0_inventory/ — parser/grammar/golden/negative tests.

The parser must not import src.engines, api, learner application modules or tests. It may read their source bytes as data.

### 3.2 First-commit scope

The first implementation commit should contain only:
1. source manifest loader and hash verifier;
2. safe UTF-8 source reader;
3. CPython 3.12 AST parser with explicit node/depth/output limits;
4. deterministic scope/candidate discovery;
5. a small initial exact extractor set only after its source grammar is proven;
6. candidate terminal classification;
7. deterministic JSON report projection;
8. parser-specific synthetic positive/negative tests and manually reviewed baseline gold records;
9. documentation of parser isolation and command usage.

Do not add:
- Pydantic capability models;
- runtime capability registry;
- router or validator generation;
- API request/response changes;
- learner-facing routing;
- new scientific dependencies;
- Redis/queue/worker infrastructure;
- database tables or migrations;
- OIDC/attestation;
- automatic merge/deploy.

### 3.3 No arbitrary expression execution

The parser may use:
- pathlib for path handling;
- hashlib for source digests;
- ast for parsing;
- dataclasses/typing for parser structures;
- json for non-canonical diagnostic output until D-06 is approved;
- a vetted JCS library only after explicit dependency approval.

The parser must not use:
- importlib to load application modules;
- eval/exec/compile;
- arbitrary function calls from parsed source;
- AST literal evaluation on untrusted expressions;
- subprocess to run application code;
- network, database, provider or secret access.

## 4. Implementation gates

| Gate | Required evidence | Failure behavior |
|---|---|---|
| G0 — source integrity | exact commit/tree/path/blob/raw hashes | stop; no report COMPLETE |
| G1 — parser isolation | no import/exec/network/secret test proof | stop; FAILED |
| G2 — candidate completeness | broad detector gold inventory and zero silent omissions | PARTIAL/FAILED |
| G3 — grammar correctness | EX01–EX18 positive/negative fixtures for implemented patterns | PARTIAL |
| G4 — binding correctness | BND001–BND020 adversarial cases for supported scope | PARTIAL |
| G5 — report integrity | schema, deterministic serialization and digest checks | FAILED |
| G6 — resource safety | parser file/node/depth/time/output limits measured | FAILED if limits unenforced |
| G7 — CI trust | read-only, secret-free, no OIDC, protected trigger policy | do not enable workflow |
| G8 — artifact safety | immutable report, partial/complete separation, read-back verification | do not publish |
| G9 — owner review | report and findings reviewed; no hidden policy decisions | no further rollout |

A report that passes G0–G8 does not automatically pass G9 or authorize a runtime change.

## 5. Suggested implementation sequence after authorization

1. **Preflight only:** refresh source manifest and report drift; no parser.
2. **Parser skeleton:** implement AST source reader, file hash verifier and deterministic traversal; no application imports.
3. **Candidate discovery:** implement CD detector inventory and terminal classification.
4. **First exact grammar:** implement one extractor with manually reviewed source-span gold records.
5. **Expand extractors:** add EX patterns in dependency order; each requires its own fixtures and review.
6. **Proof graph:** connect source, scope, binding, candidate, record, invariant and report nodes.
7. **Report validation:** schema, canonicalization and digest after D-06 choice.
8. **Adversarial suite:** A01–A80, BND001–BND020, parser safety and resource tests.
9. **Local report-only run:** no workflow or production integration.
10. **Separate CI authorization:** add a secret-free read-only report job after explicit C approval.
11. **Review report:** owner reviews counts, unresolved syntax, FP/FN and source drift.
12. **Stop:** no shadow schema/routing or runtime integration without a separate authorization.

## 6. Hard stop conditions

Stop immediately and request clarification/approval if:
- main HEAD/tree differs from the pinned source baseline;
- any required file is missing or hash-mismatched;
- a parser pattern requires importing or executing application code;
- a candidate is silently dropped or cannot be classified;
- a required binding is dynamic or ambiguous;
- a capability ID grammar conflict affects identity interpretation;
- the source manifest is incomplete;
- resource limits are not enforceable;
- parser output is nondeterministic;
- gold inventory is not independently reviewed;
- the proposed change expands beyond the approved path list;
- a dependency, workflow permission, secret, OIDC, database or deployment change becomes necessary;
- an owner decision is being assumed rather than recorded.

## 7. Approval packet for the first commit

The first implementation authorization must specify:
- repository and exact base commit SHA;
- new implementation branch name;
- exact allowed file paths;
- whether tests and report schema may be added;
- whether dependencies are prohibited or explicitly named;
- permitted commands and test scope;
- whether CI workflow is excluded from the first commit;
- expected artifact/report output location;
- whether a PR may be created;
- explicit statement that merge and deployment are not authorized.

The default first-commit scope should exclude CI workflow changes and exclude merge/deployment. CI can be a separate authorized follow-up after local deterministic behavior is demonstrated.

## 8. Current branch and change boundary

- Application main remains the source baseline recorded above in the current verification.
- Architecture documents are being updated on docs/mindloom-architecture-plan.
- This batch changes no application source and does not merge the documentation branch.
- Main branch is reported protected=false by the GitHub branch API; no repository rulesets were returned.
- External Render/Vercel auto-deploy settings remain unverified.
- Do not use branch protection assumptions as a substitute for explicit approval.

## 9. Current status

- Research handoff checklist: prepared.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- CI workflow changes: NOT AUTHORIZED.
- PR creation for implementation: NOT AUTHORIZED.
- Merge: NOT AUTHORIZED.
- Deployment: NOT AUTHORIZED.
- Database migration and secrets/OIDC changes: NOT AUTHORIZED.

## 10. Next batch

**Batch 316 — PR0 Source Manifest Refresh and Critical-File Coverage Audit.**

- Re-verify the current main commit/tree and compare all critical source/test/workflow paths with the historical Batch 263 manifest.
- Identify changed, added, deleted, renamed and untracked required source paths.
- Reconcile the exact parser scope before any implementation request.
- Documentation-only; no parser, tests, workflow, source, merge or deployment changes.
