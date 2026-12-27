# PR0 Static Parser Implementation Risk Review and Minimal Safe File/Module Impact Map — Batch 264

**Document ID:** MINDLOOM-ARCH-269  
**Research batch:** 264  
**Status:** IN_RESEARCH / DRAFT — file impact plan only; no implementation authorized  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

---

## 1. Executive result

The repository already contains scripts/audit_engine_dependencies.py, but it is not a safe foundation for the PR0 static-only parser without refactoring:

- it imports capability_catalog, GlobalCore and library_readiness at module import time;
- it builds inventory from runtime capability_catalog/GlobalCore data;
- it combines AST test-reference discovery with runtime engine instantiation;
- tests/test_engine_dependency_audit.py calls build_inventory(), so that test is a runtime inventory test, not a pure static parser test.

The existing audit is useful as a separate runtime declaration/dependency inventory. It must not be imported or executed by the PR0 static parser, because doing so crosses the application import/constructor boundary and can trigger side effects or optional imports.

The safest minimal PR0 design is a new pure-standard-library static parser, a versioned report schema, isolated synthetic AST tests and one separate CI job. It should not modify src/engines, api/index.py, frontend, Supabase or runtime dependencies.

The exact current CI workflow file path was not established through the available repository file lookup. No workflow path should be guessed; the path must be identified from the workflow metadata/repository tree before any edit.

## 2. Existing repository components inspected

| Path | Current role | PR0 implication |
|---|---|---|
| scripts/audit_engine_dependencies.py | runtime declaration/dependency inventory; imports GlobalCore/capability_catalog/library readiness | do not import from static parser |
| tests/test_engine_dependency_audit.py | calls build_inventory() and validates runtime inventory/test bindings | preserve; do not relabel as static parser coverage |
| requirements.txt | production/base Python dependencies | no parser dependency needed |
| requirements-optional/science-core.txt | optional SymPy/NumPy/SciPy/Pint/Pymunk/Z3 group | must remain separate; PR0 must not install it |
| src/engines/global_core.py | source of 25 subject factory/alias declarations | read as text only |
| src/engines/cross_discipline_capabilities.py | 31 shared handler declarations | read as text only |
| src/engines/question_router.py | router policy declarations | read as text only |
| src/engines/output_validator.py | validator policy declarations | read as text only |
| api/index.py | API subject schema/persistence boundary | read as text only |
| tests/test_subject_engine_capability_matrix.py | 55 literal direct execution cases | parse as text only |

### 2.1 Why the current dependency audit script cannot be imported

Its module-level imports include:
- src.engines.capability_catalog.capability_catalog;
- src.engines.global_core.GlobalCore;
- src.engines.library_readiness._LIBRARY_GROUPS.

The script's build_inventory uses those runtime objects to enumerate engine declarations and package/test bindings. This is appropriate for its current runtime audit purpose, but it is not a non-importing AST inventory.

Do not:
- import build_inventory into the static parser;
- use its runtime manifest as the sole source of truth;
- claim it is safe merely because it also imports ast;
- reuse its output as proof of a no-side-effect source scan.

A later refactor could separate pure AST utilities from runtime inventory, but that is a distinct compatibility change and is not required for minimal PR0.

## 3. Minimal PR0 file impact proposal

### New files (proposed)

| Proposed path | Purpose | Dependency policy |
|---|---|---|
| scripts/ccm_static_inventory.py | parse pinned source bytes and emit raw CCM records without importing application modules | Python standard library only |
| architecture/schemas/ccm-report-1.0.0.schema.json | validate the report envelope and record arrays | no runtime dependency |
| tests/test_ccm_static_inventory.py | pure in-memory AST source fixtures and count/parity tests | unittest/stdlib |
| tests/test_ccm_determinism.py | JCS golden vectors, two-process output comparison and digest tests | pinned canonicalizer only if already approved; otherwise stdlib-compatible implementation review |
| tests/test_ccm_import_guard.py | subprocess import/side-effect guard for the separate manifest-only phase | stdlib/process harness |
| architecture/reports/ccm/README.md | explain report status, verification command and evidence bundle | documentation only |

The generated CCM report should initially be a CI artifact, not a committed generated file. This avoids stale report blobs and accidental mixing of source evidence with architecture prose.

### Existing file change (proposed, only after path verification)

| File | Change | Risk |
|---|---|---|
| exact existing GitHub Actions workflow path (not yet identified) | add a separate report-only PR0 job, pinned to the current commit and read-only permissions | CI-only; no application runtime change |

The workflow path remains UNKNOWN. Common guessed filenames were not found; do not create a second CI workflow until the existing workflow path and job topology are confirmed.

## 4. Files explicitly out of scope

PR0 must not modify:
- any of the 25 files under src/engines/*_engine.py;
- src/engines/global_core.py;
- src/engines/cross_discipline_capabilities.py;
- src/engines/engine_registry.py;
- src/engines/source_grounded_subject_engine.py;
- src/engines/question_router.py;
- src/engines/output_validator.py;
- src/engines/demand_driven_subject_engine.py;
- api/index.py;
- frontend/ or app/ UI files;
- Supabase migrations or database schema;
- requirements.txt or requirements-optional/science-core.txt;
- Render/Vercel deployment configuration;
- provider credentials, budgets or account settings.

The source files are read-only inputs to the report.

## 5. Parser execution architecture

### Phase A — pure static parser

- Read exact source bytes from the pinned repository checkout.
- Compute SHA-256 before decoding.
- Decode UTF-8 strictly.
- Parse with Python AST.
- Interpret only the node patterns documented in Batch 248.
- Emit source spans, raw declarations and unresolved findings.
- Do not import application modules.
- Do not instantiate engines.
- Do not call capability loaders or handlers.
- Do not load optional packages.
- Do not access DB, network, providers, secrets or application state.

### Phase B — report validation

- Validate JSON against the pinned Draft 2020-12 schema.
- Validate expected counts and qualified identity uniqueness.
- Validate source commit and file SHA binding.
- Canonicalize using the approved JCS implementation.
- Compute report digest.
- Run determinism comparison in two separate processes.

### Phase C — optional guarded manifest-only parity

Only after owner approval and a passing import guard:
- run a separate process;
- import only the required engine registry modules;
- instantiate the minimal subject engine constructors needed for manifest inspection;
- call capability_manifest only;
- do not call loader or execute;
- record import graph, side-effect attempts, dependency loads and constructor failures;
- compare runtime declaration rows with static AST records.

Phase C is not part of the pure static parser. It must have a separate evidence status. If the import guard fails, do not run it.

## 6. Why one combined script is unsafe

Combining static parsing, engine imports, manifest enumeration, handler execution, oracle calls and report generation would make it impossible to prove which stage caused a side effect or discrepancy.

Keep separate:
- parser;
- manifest-only runtime observer;
- handler test runner;
- independent oracle runner;
- resource benchmark;
- report assembler.

The PR0 parser must remain useful even if every application module fails to import.

## 7. CI integration risk review

### Permissions
- contents: read;
- actions: read where run metadata is collected;
- id-token: none unless a future stable artifact attestation is explicitly approved;
- pull-requests: read only if needed for report annotations;
- no write permissions.

### Trigger behavior
- pull_request: read-only report job for source changes;
- push to main: optional baseline report;
- workflow_dispatch: owner/operator-triggered exact commit;
- never execute privileged workflow context on untrusted fork code.

### Failure behavior
- parser/AST/count/digest failure: PR0 job fails;
- unknown oracle/resource evidence: report remains UNKNOWN, not a parser failure;
- missing workflow artifact: evidence status unavailable;
- no automatic merge or deployment.

### Runtime impact
- no application process starts;
- no production services restart;
- no DB access;
- no optional scientific packages installed;
- no learner request is affected.

## 8. Rollback

PR0 rollback is file/CI-only:
1. disable/remove the dedicated PR0 job;
2. revert new parser/schema/tests/report documentation files;
3. retain the failed CI run and its evidence as historical records;
4. do not modify runtime capability declarations;
5. do not roll back or migrate any database;
6. do not deploy.

If the parser is later integrated into an existing dependency-audit script, that refactor must be a separate PR with its own tests.

## 9. Minimal change count

Expected initial implementation footprint:
- 5–6 new files;
- 1 existing CI workflow file change after exact path discovery;
- 0 changes to the 25 engines;
- 0 changes to API/frontend/DB;
- 0 new production dependencies;
- 0 handler executions;
- 0 database/network/provider calls.

This is a proposed minimal footprint, not an approved implementation plan. Actual count may change only after code review.

## 10. Preflight blockers

- D-01–D-14 pending.
- PR0 implementation authorization not recorded.
- Exact workflow path not identified.
- JCS implementation choice and licensing must be finalized.
- Static parser and manifest-only runtime must remain separate.
- Current main baseline 58b2f... verified; re-check it again at implementation-branch creation.
- No source code or test modifications are authorized in the current research state.

## 11. Next batch

**Batch 265 — PR0 Parser Test Fixture Catalogue and Static Grammar Coverage Matrix.**

- Define exact synthetic AST snippets for each supported grammar pattern and malformed/dynamic pattern.
- Map each parser branch to at least one positive and negative fixture.
- Include shared tuple registry, aliases, inherited declarations, router maps, validator branches and generated test references.
- Define parser coverage reporting without executing target code.
- Documentation-only; no tests or implementation until owner approval.

## 12. Source evidence

- scripts/audit_engine_dependencies.py — SHA fa2576f3b801b96ca4852fd3dfc4eb55410f5ade.
- tests/test_engine_dependency_audit.py — SHA f9087852455aef59a09aaf5a5cc70d77eeddcc6e.
- requirements.txt — SHA 90fda6a87ec984f543e9f3d4bb28be4e973110d3.
- requirements-optional/science-core.txt — SHA eb9af00b4464e7396b50a297c024a1ab163f02bc.
- Source baseline main: 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.

No source code, test, dependency, workflow, API, database, migration, merge or deployment changed in this batch.


## 13. Batch 264 supplementary source-level verification

The three files listed in Section 2 were fetched directly from the verified main baseline during this batch. Their returned GitHub blob SHAs match the source evidence already recorded above:
- `scripts/audit_engine_dependencies.py`: `fa2576f3b801b96ca4852fd3dfc4eb55410f5ade`.
- `tests/test_engine_dependency_audit.py`: `f9087852455aef59a09aaf5a5cc70d77eeddcc6e`.
- `requirements-optional/science-core.txt`: `eb9af00b4464e7396b50a297c024a1ab163f02bc`.
- `src/engines/library_readiness.py`: `1195759baa87f83910d0eeabc77ed1c802360573`.

### 13.1 Additional audit-script hazards

The direct source inspection confirms further reasons not to reuse `scripts/audit_engine_dependencies.py` as the PR0 static parser:

1. **Import-time global mutation:** it inserts the repository root into `sys.path` before importing MindLoom modules.
2. **Runtime enumeration inside a function named build_inventory:** it constructs `GlobalCore()`, iterates `core.subjects`, calls `capability_catalog(...)`, and reads `_LIBRARY_GROUPS`.
3. **Runtime enumeration inside static test discovery:** `_execution_test_binding_index` invokes `GlobalCore().subjects` when resolving a loop over the canonical subject registry.
4. **Silent incomplete parse index:** `_test_binding_index` and `_execution_test_binding_index` catch source read/parse/Unicode failures and continue. The output does not include a first-class completeness ledger for every skipped test file.
5. **Unbounded parsing:** test files are read wholly and passed to `ast.parse` without pre-parse byte limits, node limits or process resource isolation.
6. **Version-sensitive source reconstruction:** `ast.unparse` is used to stringify receiver expressions; the parser runtime version is not recorded as part of a content-addressed parser receipt.
7. **Runtime package-group contract coupling:** package mappings and requirement resolution are joined to `_LIBRARY_GROUPS`, a production module import. This is useful runtime audit context but disqualifies the script from a static-only dependency boundary.
8. **Validation remains runtime-backed:** `validate_inventory` again reads `GlobalCore().subjects` and `_LIBRARY_GROUPS`; it cannot be imported by a static-only validator.

The existing test file imports `build_inventory` and invokes it repeatedly. Its green result validates this combined runtime audit path; it does not validate a pure static parser.

### 13.2 CI evidence refined

The exact push run `51945077672` on main commit `58b2f5a...` was inspected at job and log level:
- Python job ID `160604096997` ran `python -m unittest discover -s tests -v` and reported 655 tests in 4.314 seconds.
- The same job installed `requirements.txt`, `requirements-optional/science-core.txt`, `pypdf` and `httpx`.
- Web job ID `160604096886` passed 2 Playwright playback tests and completed `npm run build`.
- Migration job ID `160604096710` validated the voice ownership migration against a disposable PostgreSQL service.
- `topic-benchmark` job ID `160604098398` was skipped.

Important distinction: the optional science dependency file says packages are installed only in workers that need them and are not part of Render's base API; the audited CI job nevertheless installs that optional group for its broad unit-test environment. The proposed PR0 job should not copy this broad dependency-install step. Its parser requires only the Python standard library and should run in a minimal job without optional scientific packages, providers or secrets.

### 13.3 Final minimal boundary

- Reuse neither the audit script nor its tests as the parser implementation.
- Keep the existing audit script/test unchanged as a separate runtime-backed audit.
- New static parser: standard library only, pinned source manifest, byte/hash verification, AST allowlist, explicit unresolved findings, deterministic report.
- Optional manifest-only comparison: separate, explicitly labelled process and separate approval; defer if hard isolation cannot be proven.
- Exact workflow path remains unknown; discover it from authoritative workflow metadata/repository tree before any CI edit.
- No source, test, dependency, workflow, API, database, migration, merge or deployment changes were made.
