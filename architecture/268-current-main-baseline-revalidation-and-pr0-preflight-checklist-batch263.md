# Current Main Baseline Revalidation and PR0 Preflight Evidence Checklist — Batch 263

**Document ID:** MINDLOOM-ARCH-268  
**Research batch:** 263  
**Status:** SOURCE BASELINE VERIFIED; PR0 PREFLIGHT READY FOR OWNER GATE, NOT AUTHORIZED  
**Repository:** boni321th-cyber/MindLoom-user  
**Current main HEAD verified:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Current documentation branch HEAD verified:** 11979d57d13b0f7141d92c7828ecef208b99c1bc

---

## 1. Executive result

This batch re-established both branch references directly through GitHub's commit lookup:

- main → 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443
- docs/mindloom-architecture-plan → 11979d57d13b0f7141d92c7828ecef208b99c1bc

The 41 critical source/test files listed below were fetched from main and their returned GitHub file SHAs matched the values recorded in Batch 249/253/254.

- 25/25 subject engine files matched.
- 7/7 shared/global/router/validator/API files matched.
- 9/9 core test files matched.

This binds the source map to the current main HEAD rather than leaving it as an unverified historical assumption.

The comparison from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa to 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 reports ahead_by=2, behind_by=0. Its compact file list was empty, but the latest commit's own diff shows deletion of a misplaced documentation-only file (architecture/190-canonical-capability-contract-versioning-and-evidence-schema-batch187.md). Therefore this batch does not claim that the entire repository had zero changed files; it establishes unchanged hashes for the 41 critical source/test files.

## 2. Branch identity evidence

| Branch | Verified commit | Commit message / interpretation |
|---|---|---|
| main | 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 | chore(architecture): remove misplaced docs-only file from main |
| docs/mindloom-architecture-plan | 11979d57d13b0f7141d92c7828ecef208b99c1bc | docs(architecture): refresh current status and README through batch 262 |

The documentation branch commit is separate from main. The 21 architecture research documents 246–266 remain on the documentation branch; they have not been merged into main.

## 3. Critical source hash verification

### 3.1 25 subject engine modules

| Subject | File SHA | Result |
|---|---|---|
| astronomy | f1b1b8790513eb5b6bbaa377e79547ca064c829b | MATCH |
| bangla | 41193fcea8ee63c511a19688ff113d1fbbd75fc0 | MATCH |
| biology | adc6aa59fbb49af3367d29867ca3fa83155e0079 | MATCH |
| chemistry | 8afcae3d504298c1fec81ede450db8128a73f0b4 | MATCH |
| economics | c244114af66e44cfce0943791c7216c437ffbbfb | MATCH |
| electronics | 35d01b8770ce057fa6168b5fa18d3d1a0ee0cbf1 | MATCH |
| english | cf2879ed7835e134c40cc1efd4f0cb05bb800ce8 | MATCH |
| geography | 04b64cf1428fe8717abe48d4bff39229d14d6014 | MATCH |
| ict | 1beb39a7851f794cff321f6fb0410d99ac65f372 | MATCH |
| mathematics | 8db1df8394f735d7994bba70dbd30a19f9165dc5 | MATCH |
| music | 2906f41fa5e44e53241b10306664c77aee50ecf3 | MATCH |
| physics | 532ac1668edc4c65babfef0f270a6125536a85d2 | MATCH |
| statistics | 7525f6e4e1c2d0e57bd9becbf7346369449e2f5e | MATCH |
| computer_science | 0f57e1e9f1076fb70486955cc912edf1387b95b6 | MATCH |
| history | af35bcd4e80887f29f975afae1d15c7823c98b45 | MATCH |
| business_management | b44b86f5779aed4346a517fb4478320f84f6755c | MATCH |
| accounting_finance | a7eb75dbc40e4558dbf7a2c30b56e6ad50a82082 | MATCH |
| psychology | ac2f7ac60c68b7ea81acfa517d1c8892df2ce80d | MATCH |
| sociology_anthropology | ef2135ee57de865a9a07baa873d76e0b6534415e | MATCH |
| political_science | 73f5ceb2a338baa66e3e790b879d17ebc3fd5ec4 | MATCH |
| philosophy_ethics | 8afee32b3e01c76a590a92239f3a5f0d2e83482b | MATCH |
| law | 9aa4c2616bafc59712a38daf4e465b9284099a3b | MATCH |
| engineering | c4e6e7fd5a42eb9a59323446aabd216465ef8cfd | MATCH |
| health_sports_science | 1a5395f1c2b208769e1f4988f7dd5c65ca03af1e | MATCH |
| arts_design | cce08edf6cb8d9f2338d4f57befc0dbf6972ffcd | MATCH |

### 3.2 Seven shared/global/router/validator/API files

| File | SHA | Result |
|---|---|---|
| src/engines/global_core.py | 9837baf2bacd2a62941dbc33e211a4149b9768c4 | MATCH |
| src/engines/cross_discipline_capabilities.py | b48e71213a02528628e29872dcb9fe585bd0d0ca | MATCH |
| src/engines/engine_registry.py | 92ffa773d1ffc447bb87d98f334a791b5337991c | MATCH |
| src/engines/source_grounded_subject_engine.py | a6217f1daee10fbfa3767d2348fb65d12e329a9f | MATCH |
| src/engines/question_router.py | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b | MATCH |
| src/engines/output_validator.py | 8801dbb55406bb51b5f92f52933346db778960a6 | MATCH |
| api/index.py | c288ab37654eb93cd88c575644b135dcce62fdee | MATCH |

### 3.3 Nine test files

| File | SHA | Result |
|---|---|---|
| tests/test_subject_engine_capability_matrix.py | cb4f2c9dfeade61b1159cb5dc80d9a144aadb279 | MATCH |
| tests/test_cross_discipline_capabilities.py | 79a8b3ed68337082d5e5dd4d40ff1a335ccf3c98 | MATCH |
| tests/test_engine_regression_200.py | 274753439b426dd227dc758f7b29ca58cb1c562c | MATCH |
| tests/test_engine_metamorphic_properties.py | 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa | MATCH |
| tests/test_chemistry_optional_adapters.py | 15ea9ae2bfd22a85d0596bc597076739f8a1408f | MATCH |
| tests/test_statistics_probability.py | b58480de444770135a6bdb62a794528ab9d13af5 | MATCH |
| tests/test_engine_edge_cases.py | 7fabf9c2abe20ea3f7beef9aa09314d70f868488 | MATCH |
| tests/test_engine_input_contracts.py | 59bf7500421d4434290d91cb80926208cf1ce2ac | MATCH |
| tests/test_subject_engine_batch.py | 14be86edcba901e4d551e66210152cdebda64efa | MATCH |

Additional test files used in detailed analysis (output validator, lesson context, dependency audit) were separately fetched and matched their recorded SHAs in Batch 253/254.

## 4. PR0 preflight evidence checklist

This checklist is a release gate specification. It does not authorize PR0 implementation.

### Gate A — owner authorization
- [ ] D-01 through D-14 explicitly approved or revised in Document 238.
- [ ] Architecture freeze commit recorded.
- [ ] Separate PR0 implementation authorization recorded.
- [ ] Scope explicitly limited to report-only inventory and its verification.

### Gate B — exact source binding
- [x] Current main HEAD identified.
- [x] 25 engine source hashes match.
- [x] Shared/global/router/validator/API hashes match.
- [x] Core test hashes match.
- [ ] Refresh the source map again at implementation-branch creation.
- [ ] Verify working tree is clean and implementation branch starts exactly at 58b2f5a... unless main advances.

### Gate C — static parser
- [ ] Parse pinned source bytes only.
- [ ] Use the approved AST node allowlist.
- [ ] Extract 25 subject factories, 19 aliases, 27 direct declarations, 31 shared declarations, 50 inherited rows and 3 global shared tools.
- [ ] Extract 69 router entries, 28 allowed subject values, 19 validator allowlist IDs and 3 shared validator branches.
- [ ] Extract 55 direct matrix references and separately capture generated 200-case regression templates.
- [ ] Report every dynamic/unresolved expression.
- [ ] Assert 111 raw registration rows without collapsing aliases.

### Gate D — runtime manifest safety
- [ ] Static AST report is generated first and remains independently usable.
- [ ] Optional manifest-only runtime enumeration is performed in a fresh, guarded subprocess.
- [ ] Verify imports and constructors only; never call capability loaders or handlers.
- [ ] Block network, database, provider, secret and project-write access.
- [ ] Record every attempted forbidden side effect.
- [ ] Compare manifest subject/capability/version/required fields to AST records.

### Gate E — report determinism
- [ ] Validate report schema Draft 2020-12.
- [ ] Canonicalize with RFC 8785 JCS.
- [ ] Verify SHA-256 digest.
- [ ] Run two fresh processes with different PYTHONHASHSEED values.
- [ ] Compare canonical bytes and digest.
- [ ] Pass Python/TypeScript JCS golden vectors.
- [ ] Include source commit, file hashes, findings and partial/unknown states.

### Gate F — evidence and artifact
- [ ] Attach exact-commit CI run identity.
- [ ] Attach parser/import-guard logs and SHA digests.
- [ ] Attach runtime manifest and parity report.
- [ ] Preserve unknown oracle/resource statuses; do not claim production readiness.
- [ ] Verify the report does not contain secrets, learner data or machine-local paths.

### Gate G — scope control
- [ ] No handler behavior changes.
- [ ] No router/API/validator behavior changes.
- [ ] No database migration.
- [ ] No optional scientific dependency installation in production.
- [ ] No merge.
- [ ] No Render/Vercel deployment.
- [ ] Separate owner approval before any later PR package.

## 5. PR0 acceptance summary

PR0 is report-only. It may create a generator, report schema, tests and CI job only after explicit authorization. It must not modify the 25-engine runtime, API route behavior, database or frontend.

Current result:
- Source baseline: verified.
- Static parser: specified, not implemented.
- Import guard: specified, not implemented.
- CCM report: schema specified, not generated.
- JCS determinism: specified, not run.
- Runtime manifest parity: not run.
- Owner approval: pending.
- Implementation authorization: not authorized.

## 6. Next batch

**Batch 264 — PR0 Static Parser Implementation Risk Review and Minimal Safe File/Module Impact Map.**

- Identify the minimum new files needed for a report-only parser and test harness.
- Confirm no production module import or application path is required for static inventory.
- Separate static parser tests from guarded manifest-only enumeration.
- Identify exact CI workflow changes and rollback method, without modifying them.
- Documentation-only until D-01–D-14 and PR0 implementation are approved.

No parser, import guard, report, test, dependency, CI workflow, API, database, migration, merge or deployment was implemented or changed in this batch.
