# PR0 Complete Test-Tree Manifest Recovery, Path-Set Reconciliation and EX18 Import Inventory Closure — Batch 332

**Document ID:** MINDLOOM-ARCH-337  
**Research batch:** 332  
**Status:** PARTIAL — known evidence sets reconciled; recursive Git tree unavailable  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 268, 321–323, 335 and 336

---

## 1. Executive result

This batch reconciles the three previously separate source evidence sets without pretending they are a complete repository manifest.

- **Set A — 41 critical files:** 25 subject engines + 7 shared/global/router/validator/API files + 9 core test files. All 41 were re-fetched at the pinned main commit and matched their previously recorded blob SHAs.
- **Set B — 20 supplementary files:** exact additional engine/runtime, test, dependency, Python, Render, workflow and audit-script paths. Document 321 states these were outside the historical 41-file core set.
- **Set C — 22 Batch 317 paths:** exact frontend, Supabase, package/config, API, GlobalCore, workflow and test paths listed in Document 322.

A direct path comparison identifies:
- A ∩ B = 0 by the explicit definition of Set B as files not in the 41-file core manifest;
- A ∩ C = 2: src/engines/global_core.py and api/index.py;
- B ∩ C = 8: render.yaml, two workflow files and five test files;
- C contributes 12 additional paths not already in A or B.

Therefore, the **known-path union across these three evidence sets is 73 unique paths** (41 + 20 + 22 − 10 overlaps). This is a reconciled count of documented path sets only. It is not a complete repository file count, not a complete Python source/test manifest, and not evidence that no other relevant paths exist.

The full recursive Git tree remains unavailable. EX18 remains PARTIAL. The complete tests/test_*.py set and all Python import edges cannot be closed from the known-path union alone.

## 2. Pinned snapshot identity

| Field | Value |
|---|---|
| Repository | boni321th-cyber/MindLoom-user |
| Branch snapshot | main |
| Commit | 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 |
| Root tree | 60c7a46e0a10fffacf5b85f347ea25ff51f5c875 |
| Historical critical manifest | 41 paths |
| Supplementary manifest | 20 paths |
| Batch 317 direct fetch set | 22 paths |
| Known union | 73 unique paths |
| Repository-wide completeness | NOT ESTABLISHED |

All path and blob claims must remain bound to this exact commit/tree. If main advances, the source manifest must be refreshed; a blob SHA alone does not establish that a path still belongs to the current branch.

## 3. Path-set reconciliation

### 3.1 Set A — 41 critical source/test files

The exact historical grouping is:
- 25 subject engine modules;
- 7 shared/global/router/validator/API files;
- 9 core engine tests.

All 41/41 blob SHAs matched the earlier recorded values when re-fetched in Batch 316. The canonical detailed SHA map remains in Document 268; do not create a second mutable copy of the 41-entry table.

### 3.2 Set B — 20 supplementary files

Document 321 lists these exact paths:

**Engine/runtime (6):**
1. src/engines/capability_catalog.py
2. src/engines/task_planner.py
3. src/engines/execution_orchestrator.py
4. src/engines/library_readiness.py
5. src/engines/demand_driven_subject_engine.py
6. src/api_rate_limit.py

**Additional tests (8):**
7. tests/test_output_validator.py
8. tests/test_question_router.py
9. tests/test_task_planner.py
10. tests/test_execution_plan_binding.py
11. tests/test_rag_knowledge_base.py
12. tests/test_vercel_api.py
13. tests/test_demand_driven_subject_engine.py
14. tests/test_global_core_manifest.py

**Toolchain/deployment/CI (6):**
15. requirements.txt
16. .python-version
17. render.yaml
18. .github/workflows/mindloom-tests.yml
19. .github/workflows/engine-dependency-audit.yml
20. scripts/audit_engine_dependencies.py

These 20 were explicitly described as additional to, not part of, the historical 41-file core manifest.

### 3.3 Set C — 22 Batch 317 direct-fetch paths

Document 322 lists these exact paths:

1. app/page.tsx
2. app/layout.tsx
3. app/globals.css
4. app/lesson-audio.mjs
5. app/tests/lesson-audio.test.mjs
6. lib/supabase.ts
7. package.json
8. next.config.ts
9. vercel.json
10. render.yaml
11. .env.example
12. playwright.config.ts
13. .github/workflows/mindloom-tests.yml
14. .github/workflows/engine-dependency-audit.yml
15. api/index.py
16. src/engines/global_core.py
17. supabase/migrations/20261223160045_mindloom_voice_job_ownership.sql
18. tests/test_vercel_api.py
19. tests/test_output_validator.py
20. tests/test_question_router.py
21. tests/test_task_planner.py
22. tests/test_execution_plan_binding.py

### 3.4 Exact overlap register

| Set C path | Existing set | Reason |
|---|---|---|
| src/engines/global_core.py | A | shared/global core file |
| api/index.py | A | API entrypoint |
| render.yaml | B | deployment manifest |
| .github/workflows/mindloom-tests.yml | B | CI workflow |
| .github/workflows/engine-dependency-audit.yml | B | CI workflow |
| tests/test_vercel_api.py | B | API test |
| tests/test_output_validator.py | B | validator test |
| tests/test_question_router.py | B | router test |
| tests/test_task_planner.py | B | planner test |
| tests/test_execution_plan_binding.py | B | plan-binding test |

Set C's 12 new paths are:
- app/page.tsx;
- app/layout.tsx;
- app/globals.css;
- app/lesson-audio.mjs;
- app/tests/lesson-audio.test.mjs;
- lib/supabase.ts;
- package.json;
- next.config.ts;
- vercel.json;
- .env.example;
- playwright.config.ts;
- supabase/migrations/20261223160045_mindloom_voice_job_ownership.sql.

The set arithmetic is 41 + 20 + 22 − 10 = 73. This is valid for the three documented path sets only. Do not label 73 as the repository's total file count or as a complete PR0 source manifest.

## 4. Why the full tree is still blocked

The following read-only acquisition attempts were made in the current environment:

| Route | Result | Evidence consequence |
|---|---|---|
| GitHub connector fetch_file on known files | works | individual file/blob acquisition only |
| fetch_file on tests or src/engines directory paths | fails | no directory enumeration |
| GitHub connector code search for known existing identifiers and exact known filenames | zero results | search index is not usable as an absence detector |
| GitHub connector fetch_commit | compact commit metadata/diff only | no recursive tree entries returned |
| GitHub connector get_repo | repository metadata only; code-index status null | no tree listing |
| Git Trees API URL through web open | inaccessible | no tree object acquired |
| GitHub archive download route | not completed | no archive bytes acquired |
| Container git ls-remote | DNS resolution failure | no remote Git transport in this execution environment |

The earlier Batch 318 investigation independently recorded that the connector exposed file retrieval and code search but no dedicated recursive tree/directory listing action. Batch 332 confirms that this remains the operative limitation.

These are environment/tool-access failures, not source-repository failures. No inference about missing files or missing tests may be drawn from them.

## 5. Tree acquisition protocol — exact required route

The authoritative source inventory must be acquired from the Git tree object, not guessed file names.

### 5.1 Preferred route: Git Trees API

For the pinned root tree:
- request GET /repos/boni321th-cyber/MindLoom-user/git/trees/60c7a46e0a10fffacf5b85f347ea25ff51f5c875?recursive=1;
- retain the exact request URL, response status, acquisition timestamp and response digest;
- inspect the response's truncated flag;
- if truncated, traverse every subtree SHA separately and recursively;
- preserve every entry's path, mode, type and SHA;
- distinguish blob, tree and commit entries;
- record symlink mode 120000, submodule mode 160000 and Git LFS pointer blobs;
- never infer completeness from a partial recursive response.

A successful HTTP response with truncated=true is NOT a complete manifest.

### 5.2 Alternative route: read-only local Git object database

If the connected GitHub action cannot retrieve tree objects:
1. obtain an authorized read-only checkout/fetch at the exact pinned commit;
2. verify HEAD equals 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
3. verify root tree equals 60c7a46e0a10fffacf5b85f347ea25ff51f5c875;
4. run git ls-tree -r --full-tree against the pinned commit;
5. preserve mode/type/blob SHA for each path;
6. do not run checkout hooks, setup scripts, package managers, imports or tests;
7. compare the local tree output with the expected root tree identity before trusting the path inventory.

A failed DNS/network request is a blocked acquisition, not an empty tree.

### 5.3 Required manifest record

Each path record must include:
- repository and commit SHA;
- root tree SHA;
- normalized repository-relative path;
- mode and object type;
- blob/tree/commit SHA;
- source role tags;
- acquisition method and receipt;
- whether bytes were fetched;
- raw-byte digest if acquired;
- file-size bytes;
- parser eligibility;
- extractor IDs that consume the path;
- evidence status and unresolved reason.

The manifest must preserve path case exactly. Case-folded collisions are findings, not automatic merges.

## 6. EX18 — bounded closure status

### 6.1 Current known-path import inventory

The 73-path evidence union contains application Python, test Python, configuration, frontend, SQL migration and workflow files. EX18's intended scope is Python import/import-from inventory across the complete approved source/test manifest, not every file in the repository.

For the known union:
- every Python path must be fetched at the pinned commit;
- import and import-from nodes must be inventoried without importing modules;
- relative import resolution must be represented as path relationships;
- unresolved import targets remain unresolved, not silently omitted;
- imports in test modules must be kept separate from production application imports;
- dynamic imports such as importlib.import_module remain dynamic-import findings;
- star imports remain unresolved unless a later exact rule is approved.

The two newly recovered test files from Batch 331 are now part of the known test evidence set and must be included in the known-path EX18 pass.

### 6.2 Why EX18 cannot yet be COMPLETE

- The complete recursive Git tree is unavailable.
- The complete tests/test_*.py set is not known.
- Other Python files may exist outside the 73 known paths.
- The 73-path union includes non-Python paths and is not itself the EX18 Python manifest.
- Import target resolution requires the full path inventory, not just import syntax.

Therefore EX18 remains PARTIAL, even if every known Python file is parsed successfully.

## 7. Path-set and evidence status invariants

- The 41-file critical set remains 41/41 SHA-matched at the pinned snapshot.
- The 20-file supplementary set remains a distinct documented set.
- The 22-file Batch 317 set remains a distinct acquisition set.
- The three sets' documented union is 73 paths after ten exact overlaps are removed.
- The 73-path union is not the full repository tree.
- No unknown path is treated as absent.
- No file is counted twice in the union.
- A path can have multiple roles but one canonical path record.
- Different paths sharing one blob SHA remain different path records.
- Same path with different commit/blob is a different snapshot record.
- A partial source manifest cannot be promoted to COMPLETE because EX14/EX16 are now located; EX18 and repository-tree completeness are separate gates.

## 8. Findings and gates

New findings:
- TREE001 — recursive Git tree acquisition unavailable in the current connected environment.
- TREE002 — repository code-search index returned zero for known positive controls.
- TREE003 — directory listing attempted through file fetch and failed.
- TREE004 — local Git transport unavailable due DNS resolution failure.
- TREE005 — full test-source set cannot be proven complete.
- TREE006 — EX18 import inventory is partial because source scope is incomplete.
- TREE007 — a truncated recursive tree response would be insufficient for COMPLETE.
- TREE008 — known-path union must not be presented as repository-wide file count.

Gate state:
- G0 pinned commit/tree identity: VERIFIED for the historical snapshot.
- G1 critical 41-file hashes: VERIFIED.
- G2 supplementary 20-file acquisition set: VERIFIED as documented individual files.
- G3 Batch 317 22-file acquisition set: VERIFIED as documented individual files.
- G4 documented path-set union: VERIFIED at 73 known paths, subject to the exact set definitions above.
- G5 complete recursive tree: BLOCKED.
- G6 complete Python/test manifest: PARTIAL.
- G7 EX18 full import inventory: PARTIAL.
- G8 PR0 implementation authorization: NOT AUTHORIZED.

## 9. Current status and authorization

- Known path sets have been reconciled without double counting.
- 73 is the unique path count within the three documented evidence sets only.
- Full repository path inventory remains unavailable.
- EX14 and EX16 are LOCATED from Batch 331.
- EX18 remains PARTIAL.
- No parser, fixtures, tests, workflows, dependencies, application source, database, migrations, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 10. Next batch

**Batch 333 — PR0 Known-Path Python Import Inventory, Import-Target Graph and Test-Source Role Reconciliation.**

- Build the exact Python subset of the 73 known paths from the three path registers.
- Fetch each known Python source blob at the pinned commit and hash-check it.
- Extract import/import-from nodes statically without executing imports.
- Resolve local import targets against the known-path set and mark external/unresolved/dynamic targets separately.
- Reconcile all known test files, including EX14 and EX16, without claiming that the test set is complete.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
