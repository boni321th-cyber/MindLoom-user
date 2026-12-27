# PR0 Source Manifest Refresh and Critical-File Coverage Audit — Batch 316

**Document ID:** MINDLOOM-ARCH-321  
**Research batch:** 316  
**Status:** SOURCE BASELINE REVERIFIED; expanded manifest proposed; implementation not authorized  
**Repository:** boni321th-cyber/MindLoom-user  
**Current main HEAD:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Current main tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 254, 268 and 320

---

## 1. Executive result

The current main commit and tree remain identical to the Batch 263 verified source baseline.

All 41 historical critical source/test files were fetched again from main and matched the exact GitHub blob SHAs recorded in Document 268:
- 25/25 subject engine files;
- 7/7 shared/global/router/validator/API files;
- 9/9 core test files;
- total 41/41 matches;
- zero mismatches.

This confirms that the 41 critical files did not change between the Batch 263 baseline and this refresh.

However, the D-01–D-14 audits identify additional files that are necessary for a complete PR0 architecture/evidence source map. This batch fetched and recorded 20 supplementary files at the same main commit:
- capability catalog, planner, orchestrator, readiness and base engine;
- API rate limiter;
- six additional integration/behavior test files plus two core registry/base tests;
- dependency manifest, Python version, Render manifest, two GitHub workflows and the existing runtime audit script.

**Updated source-scope recommendation:** the initial PR0 evidence manifest should contain at least 61 files (41 critical baseline files + 20 supplementary files), subject to the final owner-approved scope and any further candidate discovery. This is a proposed minimum, not a claim that every relevant repository file has been enumerated.

## 2. Main branch identity

GitHub branch and commit lookups returned:

| Field | Value |
|---|---|
| Repository | boni321th-cyber/MindLoom-user |
| Branch | main |
| Commit SHA | 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 |
| Tree SHA | 60c7a46e0a10fffacf5b85f347ea25ff51f5c875 |
| Branch protected flag | false |
| Repository rulesets endpoint | empty list |

The branch protection details endpoint returned 403; the branch object itself reports protected=false. No claim is made about external Render/Vercel deployment configuration.

## 3. Historical 41-file manifest revalidation

Document 268 contains the complete 41-file source map and expected SHAs. Every file was fetched again from main at the current commit.

| Group | Expected | Re-fetched | SHA matches | Mismatch |
|---|---:|---:|---:|---:|
| Subject engine modules | 25 | 25 | 25 | 0 |
| Shared/global/router/validator/API | 7 | 7 | 7 | 0 |
| Core engine tests | 9 | 9 | 9 | 0 |
| **Total** | **41** | **41** | **41** | **0** |

The full 41 expected SHAs remain in Document 268. This batch did not duplicate the entire table to avoid creating a second independently editable source map.

## 4. Supplementary source files re-fetched

The following files were not part of the historical 41-file core manifest but are required to understand planner admission, output validation, request limits, dependency readiness, runtime behavior and CI/deployment trust.

### 4.1 Additional engine/runtime source

| File | Current blob SHA | Why it belongs in the expanded scope |
|---|---|---|
| src/engines/capability_catalog.py | fec7fbb5365bc224d9609f020cc9f830e32f90c7 | declaration catalog, manifest hash, placeholder schemas, runtime-backed enumeration |
| src/engines/task_planner.py | c0eaedb5f42f33ab292735fbf6defce3f5169e42 | capability membership and plan construction |
| src/engines/execution_orchestrator.py | 3a0463ab8c79d04616d205c5a1acbc8ff4bb1124 | plan binding, dispatch and post-execution validator |
| src/engines/library_readiness.py | 1195759baa87f83910d0eeabc77ed1c802360573 | dependency discoverability and execution-location declarations |
| src/engines/demand_driven_subject_engine.py | c7c86332a13e3eae19970c10f346ea555f179b51 | CapabilitySpec, lazy loader and execute path |
| src/api_rate_limit.py | 0bcbeec1a4238a99872aa4a886065e03fe6c8055 | guest/authenticated request-rate limits |

### 4.2 Additional tests

| File | Current blob SHA | Why it belongs in the expanded scope |
|---|---|---|
| tests/test_output_validator.py | 449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44 | output validation branches and orchestrator behavior |
| tests/test_question_router.py | 758bf37f610225b7748d20e751b7f22721d224d1 | LLM route grounding and subject/capability contract |
| tests/test_task_planner.py | 0a4b299d9dfa61bbd13aa635b7385c9a1f866eb1 | plan capability membership |
| tests/test_execution_plan_binding.py | 819248f95906ab3df9ad45ef254e1936bda227ca | stale plan and route binding |
| tests/test_rag_knowledge_base.py | dbffb46a792ac76e81a32c167ff6fa9030693fda | retrieval handler behavior |
| tests/test_vercel_api.py | b998a84850a28334ef4d3602b19860d061382d97 | API entrypoint behavior |
| tests/test_demand_driven_subject_engine.py | 5679694852d8537943d21eb5cf5b99ab106ef92b | CapabilitySpec and lazy execute contract |
| tests/test_global_core_manifest.py | 9f719915ef06301b02635a7e9602065b0d8ec101 | GlobalCore manifest and alias behavior |

### 4.3 Build, deployment and CI configuration

| File | Current blob SHA | Why it belongs in the expanded scope |
|---|---|---|
| requirements.txt | 90fda6a87ec984f543e9f3d4bb28be4e973110d3 | runtime dependencies and version bounds |
| .python-version | e4fba2183587225f216eeada4c78dfab6b2e65f5 | local/runtime Python version |
| render.yaml | 02f46afd35cf1c6254127a2d6b5ea41846ce4f02 | service topology and deployment config |
| .github/workflows/mindloom-tests.yml | 3e0199e343747893346564d20b847d38127bf20b | unit/browser/build/migration/manual benchmark CI |
| .github/workflows/engine-dependency-audit.yml | 66bc04ce510439552b019767b6e59fade8de734b | current runtime-backed dependency audit workflow |
| scripts/audit_engine_dependencies.py | fa2576f3b801b96ca4852fd3dfc4eb55410f5ade | existing runtime-backed audit script; must not be reused as static PR0 parser |

The supplementary files are bound to the current main commit. No historical SHA comparison is claimed for these 20 files because they were not included in the Batch 263 41-file manifest.

## 5. Coverage implications

The expanded manifest is required because the 41-file baseline alone cannot explain or verify:
- whether the planner enforces route dispositions;
- whether the orchestrator validates plans before/after execution;
- how catalog hashes are produced and compared;
- whether capability input/output schemas exist;
- how guest/authenticated request quotas work;
- whether dependencies are actually ready or merely discoverable;
- how validator behavior is tested;
- how retrieval aliases are exercised;
- which Python/runtime/dependency versions are declared;
- which workflows run on PRs and main;
- whether existing audit tooling imports application code.

A future source manifest should distinguish:
- **core extraction scope** — files needed for EX01–EX18 and CD001–CD048;
- **policy/integration scope** — planner, orchestrator, catalog, API, rate limiter and validator;
- **test evidence scope** — direct, integration, regression and optional dependency tests;
- **toolchain/trust scope** — requirements, Python version, workflows, deployment manifest and scripts.

Do not combine all files into one undifferentiated parser target. Each file needs a declared role and extractor dependency map.

## 6. New scope candidates not yet exhaustively reviewed

The following areas may require further additions after directory-tree review:
- additional API route/test files beyond the eight listed;
- migration files and Supabase schema/RPC definitions;
- frontend TypeScript capability/subject contract files;
- Vercel configuration and project-specific deployment settings;
- test configuration, pytest/unittest configuration and lock files;
- package manifests and generated client schemas;
- documentation files that define canonical owner decisions.

These are not silently included in the 61-file count. The source manifest remains PARTIAL until the owner-approved PR0 scope explicitly includes or excludes them.

## 7. Source drift result

For the historical 41-file set:
- no file SHA changed;
- no required file was missing;
- no path rename was observed;
- no content mismatch was observed.

For the supplementary 20-file set:
- all paths were fetched successfully from the same pinned main commit;
- current SHAs are recorded above;
- no prior 41-file baseline exists for comparison.

This is a source-manifest refresh, not a complete repository tree audit. It does not prove that there are no other relevant files outside the inspected paths.

## 8. PR0 source-manifest recommendation

Before parser implementation, create one manifest artifact containing:
- repository and exact commit/tree;
- normalized path and Git file mode;
- Git blob SHA;
- raw SHA-256;
- file role(s);
- extractor IDs that consume the file;
- required/optional scope status;
- source-set digest;
- refresh timestamp in a noncanonical receipt;
- owner approval reference for any exclusions.

Manifest generation must be deterministic and must fail if a required file is missing or has a different blob. Do not automatically add every new file to the required set; report source-set drift and require review.

## 9. Findings

- MAN001 — current main HEAD/tree are unchanged from Batch 263.
- MAN002 — all 41 historical critical files match their recorded SHAs.
- MAN003 — 20 supplementary files are now identified and SHA-bound at the same main commit.
- MAN004 — expanded minimum source scope is at least 61 files, subject to further repository tree review and owner scope approval.
- MAN005 — planner/catalog/orchestrator/readiness/rate-limit/test/workflow files are necessary to audit the actual D-01–D-14 behavior.
- MAN006 — existing scripts/audit_engine_dependencies.py is runtime-backed and must not be used as the static PR0 parser.
- MAN007 — source manifest is not yet exhaustive; frontend, migration, additional API/test and deployment config paths still require scope review.
- MAN008 — PR0 implementation remains unauthorized.

## 10. Current status

- Main source baseline: reverified.
- Historical critical manifest: 41/41 SHA matches.
- Supplementary manifest: 20 additional files fetched and SHA-bound.
- Expanded source scope: at least 61 files, not yet exhaustive.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No parser, test, schema, workflow, dependency, source, database, merge or deployment changes.

## 11. Next batch

**Batch 317 — PR0 Frontend, Migration and Deployment Scope Audit: Closing the Remaining 61-File Manifest Gaps.**

- Inspect frontend capability/subject contract files, Supabase migrations/RPCs, remaining API/test files and deployment config.
- Determine which paths affect the static inventory versus only downstream compatibility.
- Expand the manifest with exact path/SHA/role or explicitly exclude with rationale.
- Documentation-only; no parser, source, tests, migrations, CI, merge or deployment changes.
